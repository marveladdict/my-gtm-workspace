"""Discovery-backed Codex work orders and evidence checks; no LLM/tool executor."""
import hashlib
from copy import copy, deepcopy
import json
from pathlib import Path

from .skill_use import require_run_capability


NOTICE = ('Python discovers, checks dependencies and validates saved evidence. '
          'Codex must separately read each complete original and author its output. '
          'No model, imported code, service, send or CRM operation is dispatched.')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_object(path):
    """Reject valid JSON scalars/arrays before consuming evidence fields."""
    value = json.loads(Path(path).read_text())
    if not isinstance(value, dict):
        raise ValueError('Evidence must be a JSON object: ' + str(path))
    return value


def local_file(root, relative):
    """Evidence may only refer to regular files within its run directory."""
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError('Evidence path must be relative.')
    path = Path(root) / relative
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Symlinks are not evidence files.')
    if not path.resolve().is_relative_to(Path(root).resolve()) or not path.is_file():
        raise ValueError('Missing or escaping evidence file: ' + relative)
    return path


def ordered(steps):
    if not isinstance(steps, list) or not steps:
        raise ValueError('A design needs at least one step.')
    if any(not isinstance(s, dict) or not isinstance(s.get('id'), str) or not s['id'] for s in steps):
        raise ValueError('Each graph step needs a nonempty string ID.')
    ids = [s['id'] for s in steps]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate or invalid step ID.')
    for step in steps:
        deps = step.get('depends_on')
        if not isinstance(deps, list) or not all(isinstance(k, str) for k in deps) or len(set(deps)) != len(deps):
            raise ValueError('Dependencies must be distinct step IDs in a list.')
    pending, result, done = list(steps), [], set()
    while pending:
        ready = [s for s in pending if set(s['depends_on']) <= done]
        if not ready:
            raise ValueError('Dependency cycle or unknown producer.')
        for step in ready:
            result.append(step)
            done.add(step['id'])
            pending.remove(step)
    return result


def prepare(hub, request, brief=None, design=None, *, authorization_id=None, run_id=None, run_dir=None):
    """A model supplies deliverable queries and a DAG, never a Python skill selector."""
    brief = {} if brief is None else brief
    design = {} if design is None else design
    if not isinstance(brief, dict) or not isinstance(design, dict):
        raise ValueError('Brief and design must be JSON objects.')
    if 'steps' in design and not isinstance(design['steps'], list):
        raise ValueError('Design steps must be a list.')
    version = design.get('discovery_version', 1)
    if type(version) is not int or version not in {1, 2}:
        raise ValueError('Unsupported discovery version in workflow design.')
    # Unversioned historical designs retain their exact retrieval semantics.
    raw = [{'query': request, 'result': hub.discover(request, limit=20, discovery_version=version)}]
    queries = design.get('queries', [])
    if not isinstance(queries, list) or len(queries) > 20:
        raise ValueError('Use at most 20 deliverable queries.')
    for query in queries:
        raw.append({'query': query, 'result': hub.discover(query, limit=20, discovery_version=version)})
    candidates = {r['id']: r for d in raw for r in d['result']['results']}
    result = {'schema_version': 1, 'kind': 'multi_skill_plan', 'objective': request,
              'operator': 'Codex', 'notice': NOTICE, 'discovery': raw,
              'external_actions': [], 'steps': [], 'missing_information': [],
              'status': 'awaiting_codex_design'}
    clashes = [c for query in raw for c in query['result']['interpretation'].get('conflicts', [])]
    if clashes:
        result.update(status='clarification_needed', conflicts=clashes,
                      missing_information=['Resolve the conflicting objective or deliverable query before selecting skills.'])
        return result
    if not design.get('steps'):
        result['missing_information'] = ['Codex must select complementary candidates, explain selection and supply dependencies.']
        return result
    seen_skills = set()
    for spec in ordered(design['steps']):
        row = hub.by_id.get(spec['skill']) or hub.by_slug.get(spec['skill'])
        if row is None:
            raise ValueError('Unknown skill: ' + spec['skill'])
        if version >= 2:
            from .workbench_guidance import COPY_HASH, COPY_CHECKPOINTS
            if (Path(row['path']).parent.name == 'campaign-copywriting'
                    and row['content_hash']['value'] == COPY_HASH
                    and spec.get('checkpoints', [])[:3] != COPY_CHECKPOINTS):
                raise ValueError('Version-2 copy plans must retain the three original confirmations.')
        if row['id'] not in candidates:
            raise ValueError('Selected skill was not returned by real discovery: ' + spec['skill'])
        if row['id'] in seen_skills:
            raise ValueError('Do not pad a workflow with repeated skills.')
        seen_skills.add(row['id'])
        if not isinstance(spec.get('reason'), str) or not spec['reason'].strip():
            raise ValueError('Explain why each skill is selected.')
        requires = spec.get('requires', [])
        if not isinstance(requires, list) or not all(isinstance(k, str) and k for k in requires):
            raise ValueError('Required brief keys must be a string list.')
        missing = [key for key in requires if brief.get(key) in (None, '', [], {})]
        review = hub.skill_use_reviews[row['id']]
        authorization = {'status': 'required', 'reason': 'Every new workflow needs its own registered review and authorization.'}
        if review['classification'] != 'local_complete' or review['reasoning_scope'] != 'complete':
            readiness = 'BLOCKED'
        elif review['instruction_application']['decision'] == 'blocked':
            readiness = 'BLOCKED'
        elif brief.get('fictional') is not True:
            readiness = 'BLOCKED'
        else:
            readiness = 'REVIEW_REQUIRED'
            if authorization_id is not None:
                try:
                    run_review = require_run_capability(hub.root, row['id'], authorization_id, run_id=run_id,
                                                       run_dir=run_dir, objective=request, brief=brief, design=design)
                except (PermissionError, ValueError, OSError, TypeError) as error:
                    authorization = {'status': 'rejected', 'reason': str(error)}
                    readiness = 'BLOCKED'
                else:
                    review = {**review, 'instruction_application': run_review['decision']}
                    authorization = {'status': 'approved', 'authorization_id': authorization_id, 'run_id': run_id}
                    readiness = 'READY_FOR_CODEX'
        result['steps'].append({**spec, 'skill_id': row['id'], 'path': row['path'],
                                'source_sha256': row['content_hash']['value'],
                                'review': review, 'readiness': readiness,
                                'authorization': authorization,
                                'missing_inputs': missing, 'execution_status': 'not_executed'})
        result['missing_information'].extend(f"{spec['id']}: {key}" for key in missing)
    states = {s['readiness'] for s in result['steps']}
    result['status'] = ('blocked' if 'BLOCKED' in states else
                        'needs_information' if result['missing_information'] else
                        'review_required' if 'REVIEW_REQUIRED' in states else 'ready_for_codex')
    return result


def retrieval_snapshot(plan):
    """Compare retrieval/design, excluding mutable permission status. No authority."""
    result = deepcopy(plan)
    result.pop('status', None)
    for step in result['steps']:
        step.pop('authorization', None)
        step.pop('readiness', None)
    for query in result['discovery']:
        for row in query['result']['results']:
            row.pop('readiness', None)
            row['instruction_use']['capabilities'].pop('instruction_application', None)
    return result


def check_run(hub, run_dir, minimum=4):
    """Validate bindings and literal excerpt reuse, not commercial/semantic truth.

    Evidence declarations are reviewable assertions, not an execution sandbox or
    authenticated log. Hashes detect drift, not dishonesty by an evidence author.
    """
    root = Path(run_dir).resolve()
    manifest = read_object(local_file(root, 'run.json'))
    brief = read_object(local_file(root, 'brief.json'))
    design = read_object(local_file(root, 'design.json'))
    plan = read_object(local_file(root, 'plan.json'))
    if brief.get('fictional') is not True or manifest.get('operator') != 'Codex':
        raise ValueError('A fictional Codex-operated run is required.')
    if manifest.get('external_actions') != [] or manifest.get('imported_code_executed') is not False:
        raise ValueError('Only text applications with no declared external operations are allowed.')
    receipt = read_object(local_file(root, 'authorization.json'))
    historical_reviews = {}
    for spec in plan['steps']:
        reviewed = require_run_capability(hub.root, spec['skill_id'], receipt.get('authorization_id'),
                                         run_id=receipt.get('run_id'), run_dir=root,
                                         objective=plan['objective'], brief=brief, design=design,
                                         purpose='historical_validation',
                                         plan_sha256=digest(local_file(root, 'plan.json')),
                                         manifest_sha256=digest(local_file(root, 'run.json')))
        if reviewed['decision'] != spec['review']['instruction_application']:
            raise ValueError('Historical review snapshot drift.')
        historical_reviews[spec['skill_id']] = reviewed
    # Archived permissions are used only as pinned historical metadata for
    # retrieval replay, never as the current authority for a new application.
    historical_hub = copy(hub)
    historical_hub.skill_use_reviews = deepcopy(hub.skill_use_reviews)
    for key, reviewed in historical_reviews.items():
        historical_hub.skill_use_reviews[key]['instruction_application'] = reviewed['decision']
    if retrieval_snapshot(plan) != retrieval_snapshot(prepare(historical_hub, plan['objective'], brief, design)):
        raise ValueError('Plan/discovery/review snapshot drift; inspect and regenerate plan.')
    if plan['status'] != 'ready_for_codex' or any(s['readiness'] != 'READY_FOR_CODEX' for s in plan['steps']):
        raise ValueError('Run was not ready for Codex.')
    steps = {s['id']: s for s in plan['steps']}
    applications = manifest['applications']
    if len(applications) < minimum or [r['step'] for r in applications] != list(steps):
        raise ValueError('Applications must cover the ordered plan and minimum distinct skills.')
    outputs, handoff_count, statuses = {}, 0, {}
    for app in applications:
        spec = steps[app['step']]
        record = read_object(local_file(root, app['record']))
        for key in ('skill_id', 'path', 'source_sha256', 'reason'):
            if record[key] != spec[key]:
                raise ValueError('Application identity/selection mismatch: ' + key)
        if record['review'] != historical_reviews[spec['skill_id']]['decision']:
            raise ValueError('Application review is stale.')
        from .workbench_guidance import validate_record_metadata
        validate_record_metadata(root, spec, record, receipt.get('run_id'), hub)
        if record.get('status') not in {'PASS', 'PARTIAL', 'FAIL', 'BLOCKED'}:
            raise ValueError('Invalid application status.')
        if not isinstance(record.get('actual_execution'), str) or not record['actual_execution'].strip():
            raise ValueError('Missing actual execution account.')
        for key in ('method_requirements_followed', 'evaluation_findings'):
            if not isinstance(record.get(key), list) or not record[key]:
                raise ValueError('Missing method or same-model evaluation.')
        if not isinstance(record.get('incomplete_requirements'), list):
            raise ValueError('Missing incomplete requirements.')
        if record['status'] == 'PASS' and record['incomplete_requirements']:
            raise ValueError('Incomplete requirements cannot PASS.')
        texts = {}
        for role in ('input', 'output'):
            ref = record[role]
            path = local_file(root, ref['path'])
            if digest(path) != ref['sha256']:
                raise ValueError('Artifact hash drift: ' + ref['path'])
            texts[role] = path.read_text()
        for ref in record.get('additional_artifacts', []):
            if digest(local_file(root, ref['path'])) != ref['sha256']:
                raise ValueError('Additional artifact drift.')
        inputs = read_object(local_file(root, record['input']['path']))
        if inputs['brief_sha256'] != digest(local_file(root, 'brief.json')):
            raise ValueError('Brief binding drift.')
        if inputs['brief'] != brief:
            raise ValueError('Actual input must preserve the supplied brief.')
        used_producers = set()
        for use in inputs['handoffs']:
            producer = use['producer']
            if use['consumer'] != app['step']:
                raise ValueError('Wrong handoff consumer.')
            if producer not in spec['depends_on'] or producer not in outputs:
                raise ValueError('Handoff producer must precede and be a dependency.')
            source = outputs[producer]
            if use['source_artifact'] != source['path'] or use['source_sha256'] != source['sha256']:
                raise ValueError('Handoff points to a different source.')
            upstream = local_file(root, source['path']).read_text()
            if not use['source_excerpt'].strip() or use['source_excerpt'] not in upstream:
                raise ValueError('Handoff source excerpt absent.')
            if not use['consumer_excerpt'].strip() or use['consumer_excerpt'] not in texts['output']:
                raise ValueError('Downstream evidence excerpt absent.')
            for key in ('data_used', 'transformation', 'omissions'):
                if not isinstance(use.get(key), str) or not use[key].strip():
                    raise ValueError('Handoff needs ' + key)
            if not isinstance(use.get('uncertainties'), list) or not use['uncertainties']:
                raise ValueError('Handoff must identify uncertainty.')
            used_producers.add(producer)
            handoff_count += 1
        if used_producers != set(spec['depends_on']):
            raise ValueError('Every dependency must have an actual handoff.')
        if record['handoffs'] != inputs['handoffs']:
            raise ValueError('Record/input handoffs differ.')
        for follow in record['method_requirements_followed']:
            if not follow['output_excerpt'].strip() or follow['output_excerpt'] not in texts['output']:
                raise ValueError('Method evidence is not present in output.')
        outputs[app['step']] = record['output']
        statuses[app['step']] = record['status']
    if sum(s in {'PASS', 'PARTIAL'} for s in statuses.values()) < minimum:
        raise ValueError('Not enough actual skill applications; blocked/failed records do not count.')
    expected_status = ('FAIL' if 'FAIL' in statuses.values() else
                       'BLOCKED' if 'BLOCKED' in statuses.values() else
                       'PARTIAL' if 'PARTIAL' in statuses.values() else 'PASS')
    if manifest.get('status') != expected_status:
        raise ValueError('Run status disagrees with application findings.')
    final = manifest['final_deliverable']
    if digest(local_file(root, final['path'])) != final['sha256']:
        raise ValueError('Final deliverable drift.')
    synthesis_ref = manifest['synthesis_input']
    synthesis_path = local_file(root, synthesis_ref['path'])
    if digest(synthesis_path) != synthesis_ref['sha256']:
        raise ValueError('Synthesis input drift.')
    synthesis = read_object(synthesis_path)
    if synthesis['brief_sha256'] != digest(local_file(root, 'brief.json')):
        raise ValueError('Synthesis brief drift.')
    if [u['producer'] for u in synthesis['contributions']] != list(steps):
        raise ValueError('Final deliverable must consume every skill output.')
    final_text = local_file(root, final['path']).read_text()
    for use in synthesis['contributions']:
        if use['consumer'] != 'final-strategy':
            raise ValueError('Wrong synthesis consumer.')
        source = outputs[use['producer']]
        if use['source_artifact'] != source['path'] or use['source_sha256'] != source['sha256']:
            raise ValueError('Synthesis source mismatch.')
        if not use['source_excerpt'].strip() or use['source_excerpt'] not in local_file(root, source['path']).read_text():
            raise ValueError('Synthesis source excerpt absent.')
        if not use['consumer_excerpt'].strip() or use['consumer_excerpt'] not in final_text:
            raise ValueError('Synthesis output excerpt absent.')
        for key in ('data_used', 'transformation', 'omissions'):
            if not isinstance(use.get(key), str) or not use[key].strip():
                raise ValueError('Synthesis needs ' + key)
        if not use.get('uncertainties'):
            raise ValueError('Synthesis uncertainty missing.')
    return {'status': 'PASS', 'applications': len(applications), 'handoffs': handoff_count,
            'final_contributions': len(synthesis['contributions']),
            'authorization': 'historical_validation_only; no new skill application authorized',
            'application_statuses': statuses, 'semantic_evaluation': 'same_model_only',
            'notice': 'Hashes, ordering and literal evidence reuse pass. No independent proof of reasoning, market results or absence of undeclared actions.'}


def check_preservation(hub, baseline):
    from scripts.catalog import validate
    errors = validate()
    if errors:
        raise ValueError('; '.join(errors))
    protected = baseline['protected_sha256']
    current = {str(p.relative_to(hub.root)): digest(p) for area in ('skills-library', 'catalog', '.agents')
               for p in (hub.root / area).rglob('*') if p.is_file()}
    if current != protected or len(hub.rows) != baseline['skill_count'] or len(hub.rows) != 158:
        raise ValueError('Protected source/catalog/native files changed.')
    return {'status': 'PASS', 'unchanged_imported_skills': len(hub.rows), 'protected_files': len(current)}
