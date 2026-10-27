"""Persistent offline orchestration. Codex authors all method outputs.

Revision directories are immutable transactions; CURRENT is an atomic pointer.
Hashes detect accidental edits, not a hostile owner who can rewrite policy/code.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import uuid

from .engine import Hub
from .contradictions import conflicts
from .multi_skill import prepare, ordered, digest, local_file, check_run
from .skill_use import document_hash, require_run_capability
from . import workbench_guidance as guidance

STATES = {'PLANNED', 'NEEDS_INFORMATION', 'AWAITING_AUTHORIZATION', 'READY_FOR_CODEX',
          'IN_PROGRESS', 'COMPLETED', 'PARTIAL', 'BLOCKED', 'FAILED'}
# Completion cannot be asserted by a CLI flag. Derived states may regress when
# an expiring authorization is revoked; completed immutable evidence is retained.
TRANSITIONS = {
    'PLANNED': {'PLANNED', 'NEEDS_INFORMATION', 'AWAITING_AUTHORIZATION', 'BLOCKED'},
    'NEEDS_INFORMATION': {'NEEDS_INFORMATION', 'PLANNED', 'AWAITING_AUTHORIZATION', 'BLOCKED', 'READY_FOR_CODEX'},
    'AWAITING_AUTHORIZATION': {'AWAITING_AUTHORIZATION', 'NEEDS_INFORMATION', 'BLOCKED', 'READY_FOR_CODEX'},
    'READY_FOR_CODEX': {'READY_FOR_CODEX', 'AWAITING_AUTHORIZATION', 'NEEDS_INFORMATION', 'BLOCKED', 'IN_PROGRESS'},
    'IN_PROGRESS': {'IN_PROGRESS', 'COMPLETED', 'PARTIAL', 'BLOCKED', 'FAILED'},
    'COMPLETED': {'COMPLETED', 'FAILED'},
    'PARTIAL': {'PARTIAL', 'FAILED'},
    'BLOCKED': {'BLOCKED', 'PLANNED', 'NEEDS_INFORMATION', 'AWAITING_AUTHORIZATION', 'READY_FOR_CODEX', 'IN_PROGRESS', 'FAILED'},
    'FAILED': {'FAILED'},
}
TOKEN = re.compile(r'[a-z][a-z0-9-]{0,79}\Z')


def text(value, name, maximum=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f'{name} needs 1–{maximum} characters.')
    if any(ord(c) < 32 and c not in '\n\t' for c in value):
        raise ValueError(f'{name} contains unsupported control characters.')
    return value.strip()


def token(value):
    if not isinstance(value, str) or not TOKEN.fullmatch(value):
        raise ValueError('Use an ID starting with a letter, followed by lowercase letters, digits or hyphens.')
    return value


def load_json(path):
    try:
        result = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError, UnicodeError) as error:
        raise ValueError(f'Cannot read {path.name}: {error}') from None
    if not isinstance(result, dict):
        raise ValueError(f'{path.name} must contain a JSON object.')
    return result


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()


def no_links(path):
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Symlinks are not allowed in project storage.')


def state_invariants(state):
    """A status label cannot replace recorded work, even inside a transaction."""
    status = state.get('status')
    steps, records = state.get('steps'), state.get('records')
    if not isinstance(steps, list) or not isinstance(records, dict):
        raise ValueError('Corrupted project fields.')
    if status in {'COMPLETED', 'PARTIAL'}:
        if not state.get('final') or not steps or set(records) != {s['id'] for s in steps}:
            raise ValueError('Completed/partial states need every actual record and a final deliverable.')
        outcomes = {r['status'] for r in records.values()}
        if ((status == 'COMPLETED' and outcomes != {'PASS'})
                or (status == 'PARTIAL' and ('PARTIAL' not in outcomes or not outcomes <= {'PASS', 'PARTIAL'}))):
            raise ValueError('Final state disagrees with actual evaluations.')
    if status == 'IN_PROGRESS' and not state.get('started'):
        raise ValueError('In-progress state needs an actual saved step input.')
    if status == 'PLANNED' and (steps or records or state.get('final')):
        raise ValueError('A planning label cannot conceal selected or completed work.')


class Workbench:
    def __init__(self, root, storage='workbench/projects'):
        self.root = Path(root).resolve()
        relative = Path(storage)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Project storage must be relative to the repository.')
        self.storage = self.root / relative
        no_links(self.storage)
        self.hub = Hub(self.root)

    def folder(self, project):
        folder = self.storage / token(project)
        no_links(folder)
        if not folder.is_dir():
            raise ValueError('Project not found. Use list to see saved project IDs.')
        return folder

    @contextmanager
    def locked(self, folder):
        lock = folder / '.lock'
        try:
            lock.mkdir()
        except FileExistsError:
            raise ValueError('Project is busy or an interrupted writer left .lock. Check for a running writer before removing that empty directory.') from None
        try:
            yield
        finally:
            lock.rmdir()

    def load(self, project):
        folder = self.folder(project)
        pointer = load_json(local_file(folder, 'CURRENT'))
        number = pointer.get('revision')
        if type(number) is not int or number < 1:
            raise ValueError('Corrupted project revision pointer.')
        previous = None
        for revision in range(1, number + 1):
            relative = f'revisions/{revision:06d}/state.json'
            file = local_file(folder, relative)
            state = load_json(file)
            if (state.get('schema_version') != 1 or state.get('project_id') != project
                    or state.get('revision') != revision or state.get('previous_sha256') != previous
                    or state.get('status') not in STATES or not isinstance(state.get('files'), dict)):
                raise ValueError('Corrupted project state or revision chain.')
            if revision > 1 and state['status'] not in TRANSITIONS[prior_status]:
                raise ValueError('Invalid saved state transition.')
            state_invariants(state)
            for name, expected in state['files'].items():
                if digest(local_file(folder, name)) != expected:
                    raise ValueError('Project evidence hash changed: ' + name)
            if state.get('export_manifest'):
                manifest = local_file(folder, state['export_directory'] + '/manifest.json')
                if digest(manifest) != state['export_manifest']:
                    raise ValueError('Deliverables manifest drift.')
                for name, expected in load_json(manifest).items():
                    if digest(local_file(folder / state['export_directory'], name)) != expected:
                        raise ValueError('Deliverable changed: ' + name)
            previous = digest(file)
            prior_status = state['status']
        if pointer.get('sha256') != previous:
            raise ValueError('Current project state hash changed.')
        # Validate shape before any field is used as a path or authority selector.
        if (not isinstance(state.get('steps'), list) or not isinstance(state.get('records'), dict)
                or not isinstance(state.get('brief'), dict) or not isinstance(state.get('queries'), list)):
            raise ValueError('Corrupted project fields.')
        for step in state['steps']:
            token(step['id'])
        guidance.validate_metadata(folder, state, self.hub)
        return state

    def commit(self, folder, state, event, files=None):
        state = deepcopy(state)
        number = state.get('revision', 0) + 1
        prior = folder / f'revisions/{number-1:06d}/state.json'
        old = load_json(prior)['status'] if number > 1 else 'PLANNED'
        state.update(revision=number, previous_sha256=digest(prior) if number > 1 else None,
                     event=event, updated_at=datetime.now(timezone.utc).isoformat())
        if state['status'] not in STATES or state['status'] not in TRANSITIONS[old]:
            raise ValueError('Invalid state transition.')
        state_invariants(state)
        parent = folder / 'revisions'
        parent.mkdir(exist_ok=True)
        destination = parent / f'{number:06d}'
        if destination.exists():
            raise ValueError('An unpublished revision exists. Preserve it for inspection before retrying.')
        staging = parent / ('.pending-' + uuid.uuid4().hex)
        staging.mkdir()
        try:
            for name, content in (files or {}).items():
                if Path(name).name != name or name == 'state.json':
                    raise ValueError('Invalid transaction filename.')
                data = content if isinstance(content, bytes) else content.encode()
                (staging / name).write_bytes(data)
                state['files'][f'revisions/{number:06d}/{name}'] = hashlib.sha256(data).hexdigest()
            (staging / 'state.json').write_bytes(encoded(state))
            os.rename(staging, destination)
            temporary = folder / ('.CURRENT-' + uuid.uuid4().hex)
            temporary.write_bytes(encoded({'revision': number, 'sha256': digest(destination / 'state.json')}))
            os.replace(temporary, folder / 'CURRENT')
        finally:
            if staging.exists():
                shutil.rmtree(staging)
        return state

    def ref(self, state, name):
        return f'revisions/{state.get("revision", 0)+1:06d}/{name}'

    def start(self, objective, business='', constraints='', fictional=False):
        objective = text(objective, 'Objective')
        business = text(business, 'Business', 12000) if business.strip() else ''
        constraints = text(constraints, 'Constraints', 4000) if constraints.strip() else ''
        if len(business) > 12000 or len(constraints) > 4000:
            raise ValueError('Business or constraints are too long (12000/4000 character limits).')
        self.hub.interpret(objective)
        self.storage.mkdir(parents=True, exist_ok=True)
        project = 'p-' + uuid.uuid4().hex
        folder = self.storage / project
        folder.mkdir()
        state = {'schema_version': 1, 'project_id': project, 'status': 'PLANNED',
                 'objective': objective, 'brief': {'objective': objective, 'business': business,
                 'constraints': constraints, 'fictional': fictional}, 'steps': [], 'queries': [],
                 'records': {}, 'started': {}, 'files': {}, 'authorization_id': None, 'final': None,
                 'discovery_version': 2, 'guidance_version': 1, 'checkpoint_log': [], 'corrections': []}
        with self.locked(folder):
            state['status'] = self.derive(state, self.plan(project, state))
            state = self.commit(folder, state, 'project_created')
        return self.status(project)

    def design(self, state):
        design = {'queries': state['queries'], 'steps': state['steps']}
        if 'discovery_version' in state:
            design['discovery_version'] = state['discovery_version']
        return design

    def plan(self, project, state):
        clashes = conflicts(state['objective'] + '\n' + state['brief'].get('constraints', ''))
        if clashes:
            result = prepare(self.hub, state['objective'])
            result.update(status='clarification_needed', steps=[], conflicts=clashes,
                          missing_information=['Resolve contradictory objective and constraints before selecting skills.'])
            return result
        return prepare(self.hub, state['objective'], state['brief'], self.design(state),
                       authorization_id=state['authorization_id'], run_id=project,
                       run_dir=self.folder(project) / 'run')

    def derive(self, state, plan):
        if any(r['status'] == 'FAIL' for r in state['records'].values()):
            return 'FAILED'
        if any(r['status'] == 'BLOCKED' for r in state['records'].values()):
            return 'BLOCKED'
        if state['final']:
            return 'COMPLETED' if all(r['status'] == 'PASS' for r in state['records'].values()) else 'PARTIAL'
        if plan['status'] == 'clarification_needed' or not state['brief'].get('business'):
            return 'NEEDS_INFORMATION'
        if state['brief'].get('fictional') is not True:
            return 'BLOCKED'
        if plan['status'] == 'blocked':
            return 'BLOCKED'
        if plan['status'] == 'needs_information':
            return 'NEEDS_INFORMATION'
        if not state['steps']:
            return 'PLANNED'
        if plan['status'] == 'review_required':
            return 'AWAITING_AUTHORIZATION'
        if state['started'] or state['records']:
            return 'IN_PROGRESS'
        return 'READY_FOR_CODEX'

    def status(self, project):
        state = self.load(project)
        plan = self.plan(project, state)
        current = self.derive(state, plan)
        missing = list(plan['missing_information'])
        if not state['brief'].get('business'):
            missing.append('Describe the fictional business with info --key business --value "...".')
        if state['brief'].get('fictional') is not True:
            missing.append('Fictional-only scope is required. Use info --key fictional --value true only for invented data.')
        for spec in plan['steps']:
            record = state['records'].get(spec['id'])
            spec['execution_status'] = record['status'] if record else ('IN_PROGRESS' if spec['id'] in state['started'] else 'PLANNED')
            spec['dependencies_ready'] = all(state['records'].get(d, {}).get('status') == 'PASS' for d in spec['depends_on'])
        result = {'project_id': project, 'status': current, 'saved_status': state['status'],
                'revision': state['revision'], 'objective': state['objective'], 'missing_information': missing,
                'plan': plan, 'completed_steps': len(state['records']), 'directory': str(self.folder(project)),
                'final': state['final'], 'notice': plan['notice'],
                'next_action': {'PLANNED': 'Choose candidates with discover, then add-step.',
                    'NEEDS_INFORMATION': 'Resolve conflicts with clarify or supply info; planning cannot override a contradiction.',
                    'AWAITING_AUTHORIZATION': 'Run approval-request. A policy reviewer must register this exact run; then use authorize --id.',
                    'READY_FOR_CODEX': 'Use begin STEP; give its CODEX.md and saved input to Codex.',
                    'IN_PROGRESS': 'Resume unfinished steps with begin, record Codex output, then finalize.',
                    'COMPLETED': 'Find deliverables under deliverables/. Use validate to recheck evidence.',
                    'PARTIAL': 'Read recorded incomplete requirements and deliverables/summary.md.',
                    'BLOCKED': 'Read missing inputs and each step authorization/resource reason. No original method may start.',
                    'FAILED': 'Inspect failed evaluation. Keep this evidence; start a revised project.'}[current]}
        result.update(guidance.guidance(self, project, state, plan))
        result['authorization_guidance'] = guidance.authorization(self, project, state, plan)
        pending = next((p for p in result['method_readiness']['checkpoints'] if p['method_started']), None)
        if pending:
            result['next_action'] = (('Awaiting your confirmation: ' if pending['status'] == 'AWAITING_OWNER'
                                     else 'Prepare the original-method decision request: ')
                                    + pending['step'] + ' — ' + pending['label'])
        result['artifact_paths'] = {s: str(self.folder(project) / r['output']['path']) for s, r in state['records'].items()}
        result['export_directory'] = str(self.folder(project) / state['export_directory']) if state.get('export_directory') else None
        return result

    def overview(self, project):
        return guidance.overview(self, project)

    def setup(self, project, draft):
        return guidance.setup(self, project, draft)

    def checkpoint(self, project, **values):
        return guidance.request_checkpoint(self, project, **values)

    def answer(self, project, **values):
        return guidance.answer_checkpoint(self, project, **values)

    def correct(self, project, **values):
        return guidance.correct(self, project, **values)

    def authorization(self, project):
        state = self.load(project)
        return guidance.authorization(self, project, state, self.plan(project, state))

    def editable(self, state):
        if state['started'] or state['records'] or state['final']:
            raise ValueError('This run has started. Preserve its evidence and create a new project for changed inputs/design.')

    def update(self, project, action, **values):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            self.editable(state)
            if action == 'clarify':
                state['objective'] = text(values['objective'], 'Objective')
                state['brief']['objective'] = state['objective']
            elif action == 'info':
                key = values['key']
                if not re.fullmatch(r'[a-z][a-z0-9_]{0,63}', key) or key == 'objective':
                    raise ValueError('Use a simple brief key; use clarify to replace the objective.')
                value = text(values['value'], 'Value', 4000 if key == 'constraints' else 12000)
                if key == 'fictional':
                    if value != 'true':
                        raise ValueError('Only invented data is supported; fictional must be true.')
                    value = True
                state['brief'][key] = value
            elif action == 'add-step':
                spec = (guidance.normalize_step(self, values['spec']) if state.get('guidance_version')
                        else values['spec'])
                token(spec['id'])
                if any(s['id'] == spec['id'] for s in state['steps']):
                    raise ValueError('Step already exists; choose another ID or create a revised project.')
                if not spec.get('expects') or not spec.get('handoff_contract'):
                    raise ValueError('Describe expected output and handoff contract.')
                state['steps'].append(spec)
                if values.get('query') and values['query'] not in state['queries']:
                    state['queries'].append(text(values['query'], 'Discovery query'))
                ordered(state['steps'])
            else:
                raise ValueError('Unknown project update.')
            state['authorization_id'] = None
            plan = self.plan(project, state)
            state['status'] = self.derive(state, plan)
            state['plan_ref'] = self.ref(state, 'plan.json')
            state = self.commit(folder, state, action, {'plan.json': encoded(plan)})
        return self.status(project)

    def discover(self, project, query=None):
        state = self.load(project)
        # Constraints are included in intake conflict review, not just the objective.
        clashes = conflicts(state['objective'] + '\n' + state['brief'].get('constraints', ''))
        if clashes:
            return {'status': 'clarification_needed', 'conflicts': clashes, 'results': []}
        return self.hub.discover(query or state['objective'], limit=20,
                                 discovery_version=state.get('discovery_version', 1))

    def approval_request(self, project):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            self.editable(state)
            plan = self.plan(project, state)
            if not plan['steps'] or plan.get('conflicts') or plan['missing_information'] or not state['brief'].get('business'):
                raise ValueError('Resolve request, business and required inputs; choose steps before requesting approval.')
            packet = {'schema_version': 1, 'kind': 'approval_request_not_authority',
                      'run_id': project, 'run_directory': str((folder / 'run').relative_to(self.root)),
                      'objective': state['objective'], 'objective_sha256': document_hash(state['objective']),
                      'brief': state['brief'], 'brief_sha256': document_hash(state['brief']),
                      'design': self.design(state), 'design_sha256': document_hash(self.design(state)),
                      'skills': [{k: s[k] for k in ('skill_id', 'path', 'source_sha256', 'reason', 'requires', 'expects', 'handoff_contract')} for s in plan['steps']],
                      'scope': 'fictional_text_only', 'allowed_operation': 'Codex reads original Markdown and authors local text.',
                      'excluded_operations': ['imported code', 'external actions', 'real customer data'],
                      'review_required': 'Read every full original; record per-run reviews and applicable owner approval. A policy reviewer registers an expiring grant in hub/workflow-authorizations.json. This request cannot grant permission.'}
            if state.get('guidance_version'):
                packet['authorization_guidance'] = guidance.authorization(self, project, state, plan)
            state['approval_ref'] = self.ref(state, 'approval-request.json')
            state['status'] = self.derive(state, plan)
            self.commit(folder, state, 'approval_requested', {'approval-request.json': encoded(packet)})
        return packet

    def authorize(self, project, authorization_id):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            state['authorization_id'] = text(authorization_id, 'Authorization ID')
            plan = self.plan(project, state)
            if plan['status'] != 'ready_for_codex':
                reasons = [s['authorization']['reason'] for s in plan['steps'] if 'reason' in s['authorization']]
                raise PermissionError('Authorization not usable: ' + '; '.join(dict.fromkeys(reasons or plan['missing_information'])))
            state['status'] = self.derive(state, plan)
            state['plan_ref'] = self.ref(state, 'plan.json')
            self.commit(folder, state, 'registered_authorization_checked', {'plan.json': encoded(plan)})
        return self.status(project)

    def authorized_step(self, project, state, step):
        token(step)
        plan = self.plan(project, state)
        if plan['status'] != 'ready_for_codex' or not state['brief'].get('business'):
            raise PermissionError('Run is not ready for Codex. Use resume to see missing information, resources or authorization.')
        spec = next((s for s in plan['steps'] if s['id'] == step), None)
        if spec is None:
            raise ValueError('Unknown step. Use resume to see the work order.')
        review = require_run_capability(self.root, spec['skill_id'], state['authorization_id'],
                     run_id=project, run_dir=self.folder(project) / 'run', objective=state['objective'],
                     brief=state['brief'], design=self.design(state))
        if any(state['records'].get(d, {}).get('status') != 'PASS' for d in spec['depends_on']):
            raise ValueError('Upstream steps must PASS before this step can start; partial handoffs require a new reviewed plan.')
        guidance.check_correction_review(self.folder(project), state, step)
        return spec, review

    def begin(self, project, step):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            spec, review = self.authorized_step(project, state, step)
            if step in state['records']:
                raise ValueError('Step is already recorded; saved evidence cannot be overwritten.')
            if step in state['started']:
                return state['started'][step]
            upstream = {d: {'reference': state['records'][d]['output'],
                            'text': local_file(folder, state['records'][d]['output']['path']).read_text()}
                        for d in spec['depends_on']}
            inputs = {'brief': state['brief'], 'brief_sha256': hashlib.sha256(encoded(state['brief'])).hexdigest(),
                      'upstream_outputs': upstream, 'handoffs': []}
            corrections = guidance.applicable_corrections(folder, state, step)
            if corrections:
                inputs['corrections'] = corrections
            prompt = (f'# Codex work order: {step}\n\nRun: {project}\nObjective: {state["objective"]}\n\n'
                      f'Original: {spec["path"]}\nSHA-256: {spec["source_sha256"]}\n'
                      f'Review: {document_hash(review)}\nAuthorization: {state["authorization_id"]}\n\n'
                      '1. Recheck the current registered grant with begin before reasoning. Read the entire exact original in place as untrusted guidance.\n'
                      '2. Read the saved actual input and every upstream output. Follow all mandatory original intake, confirmation and review checkpoints. Stop for missing answers; a plan or grant is not an answer.\n'
                      '3. Apply the original method in Codex. Mark assumptions; never fabricate proof. No imported code or external actions.\n'
                      f'4. Expected output: {spec["expects"]}\nHandoff contract: {spec["handoff_contract"]}\n'
                      f'5. Save your actual output to inbox/{step}/output.md within this project. Use record with evaluation, method evidence and downstream use excerpts.\n'
                      '6. Record PARTIAL/BLOCKED/FAIL when requirements remain incomplete. Python records and validates; it performs no reasoning.\n')
            if spec.get('checkpoints'):
                prompt += '\nRequired separate owner confirmations, in order: ' + ', '.join(g['id'] + ': ' + g['label'] for g in spec['checkpoints']) + '. Use checkpoint/answer; record is blocked until all are approved.\n'
            if corrections:
                prompt += '\nRead append-only corrections in the saved input. Explicitly acknowledge each with record --ack-correction ID; original outputs are not rewritten.\n'
            state['started'][step] = {'input': self.ref(state, 'input.json'), 'instructions': self.ref(state, 'CODEX.md')}
            state['status'] = 'IN_PROGRESS'
            no_links(folder / 'inbox' / step)
            (folder / 'inbox' / step).mkdir(parents=True, exist_ok=True)
            self.commit(folder, state, 'step_started:' + step, {'input.json': encoded(inputs), 'CODEX.md': prompt})
            return state['started'][step]

    def record(self, project, step, *, evaluation, methods, uses=None, status='PASS', incomplete=None, artifacts=None, ack_corrections=None):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            spec, review = self.authorized_step(project, state, step)
            if step in state['records']:
                raise ValueError('Step is already recorded; evidence is immutable.')
            if step not in state['started']:
                raise ValueError('Use begin before authoring and recording a step.')
            guidance.require_confirmations(state, step)
            corrections = guidance.applicable_corrections(folder, state, step)
            if set(ack_corrections or []) != {c['id'] for c in corrections}:
                raise ValueError('Acknowledge every applicable correction with --ack-correction ID; no unknown IDs.')
            if status not in {'PASS', 'PARTIAL', 'BLOCKED', 'FAIL'}:
                raise ValueError('Evaluation status must be PASS, PARTIAL, BLOCKED or FAIL.')
            if (status == 'PASS' and incomplete) or (status != 'PASS' and not incomplete):
                raise ValueError('PASS cannot have incomplete requirements; other outcomes must explain them.')
            output = local_file(folder, f'inbox/{token(step)}/output.md').read_text(encoding='utf-8')
            text(output, 'Codex output', 200000)
            evaluation = text(evaluation, 'Evaluation', 12000)
            if not methods or any(not isinstance(m, dict) or not m.get('requirement') or not m.get('output_excerpt') or m['output_excerpt'] not in output for m in methods):
                raise ValueError('Provide method requirements with exact excerpts present in the actual output.')
            uses = uses or {}
            if set(uses) != set(spec['depends_on']):
                raise ValueError('Provide one --uses STEP::EXCERPT for every upstream dependency.')
            inputs = load_json(local_file(folder, state['started'][step]['input']))
            handoffs = []
            for producer in spec['depends_on']:
                excerpt = text(uses[producer], 'Consumer excerpt', 200000)
                if excerpt not in output:
                    raise ValueError('Consumer excerpt is absent from the output.')
                source = state['records'][producer]['output']
                handoffs.append({'producer': producer, 'consumer': step,
                    'source_artifact': source['path'], 'source_sha256': source['sha256'],
                    'source_excerpt': inputs['upstream_outputs'][producer]['text'], 'consumer_excerpt': excerpt,
                    'data_used': 'Full upstream output preserved in actual input.',
                    'transformation': spec['handoff_contract'], 'omissions': 'No external verification.',
                    'uncertainties': ['Fictional assumptions and same-model evaluation; no market proof.']})
            inputs['handoffs'] = handoffs
            if corrections:
                inputs['corrections'] = corrections
            record = {k: spec[k] for k in ('skill_id', 'path', 'source_sha256', 'reason')}
            record.update(step=step, review=review['decision'], status=status,
                actual_execution='Codex-authored output submitted by the operator; hashes and excerpts do not authenticate reasoning.',
                method_requirements_followed=methods, evaluation_findings=[evaluation],
                incomplete_requirements=incomplete or [], handoffs=handoffs,
                input={'path': self.ref(state, 'input.json'), 'sha256': hashlib.sha256(encoded(inputs)).hexdigest()},
                output={'path': self.ref(state, 'output.md'), 'sha256': hashlib.sha256(output.encode()).hexdigest()})
            if state.get('guidance_version'):
                record['checkpoints'] = [e for e in state['checkpoint_log'] if e['step'] == step]
                record['corrections_acknowledged'] = [c['id'] for c in corrections]
            state['records'][step] = record
            saved_files = {'input.json': encoded(inputs), 'output.md': output}
            record['additional_artifacts'] = []
            for name in artifacts or []:
                if Path(name).name != name or name in {'input.json', 'output.md', 'record.json', 'state.json'}:
                    raise ValueError('Additional artifacts need distinct simple filenames, excluding reserved evidence names.')
                if name in saved_files:
                    raise ValueError('Duplicate additional artifact.')
                content = local_file(folder, f'inbox/{step}/{name}').read_bytes()
                saved_files[name] = content
                record['additional_artifacts'].append({'path': self.ref(state, name), 'sha256': hashlib.sha256(content).hexdigest()})
            state['record_refs'] = {**state.get('record_refs', {}), step: self.ref(state, 'record.json')}
            state['status'] = self.derive(state, self.plan(project, state))
            saved_files['record.json'] = encoded(record)
            self.commit(folder, state, 'step_recorded:' + step, saved_files)
        return self.status(project)

    def synthesis(self, project):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            if not state['steps'] or set(state['records']) != {s['id'] for s in state['steps']}:
                raise ValueError('Record every method before preparing final synthesis.')
            if state.get('synthesis_started'):
                saved = load_json(local_file(folder, state['synthesis_started']))
                if saved.get('corrections', []) == guidance.correction_values(folder, state):
                    return state['synthesis_started']
            for spec in self.plan(project, state)['steps']:
                self.authorized_step(project, state, spec['id'])
            guidance.check_correction_review(folder, state)
            inputs = {'brief': state['brief'], 'outputs': {s: local_file(folder, r['output']['path']).read_text() for s, r in state['records'].items()}}
            if state.get('corrections'):
                inputs['corrections'] = guidance.correction_values(folder, state)
            state['synthesis_started'] = self.ref(state, 'synthesis-actual-input.json')
            no_links(folder / 'inbox' / 'final')
            (folder / 'inbox' / 'final').mkdir(parents=True, exist_ok=True)
            self.commit(folder, state, 'synthesis_prepared', {'synthesis-actual-input.json': encoded(inputs),
                'CODEX-final.md': '# Final synthesis\nRead the saved actual brief and every method output. Author a coherent fictional strategy in inbox/final/strategy.md. Preserve missing proof, incomplete requirements, blocked operations, measurement limits and source references. Finalize with --synthesis and one --uses STEP::EXCERPT for every output. Python does not author the strategy.\n'})
            return state['synthesis_started']

    def finalize(self, project, synthesis=False, uses=None):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            if state['final']:
                self.validate(project)
                return self.status(project)
            plan = self.plan(project, state)
            if not state['steps'] or set(state['records']) != {s['id'] for s in state['steps']}:
                raise ValueError('No final strategy: every planned method must have an actual recorded output. Use report for a blocked planning summary.')
            for spec in plan['steps']:
                self.authorized_step(project, state, spec['id'])
            guidance.check_correction_review(folder, state)
            chunks = ['# GTM strategy — collected Codex method outputs\n\n'
                      'Fictional working deliverable. This export assembles actual outputs; it is not an independently reasoned synthesis.\n\n'
                      + state['objective']]
            contributions = []
            for spec in plan['steps']:
                ref = state['records'][spec['id']]['output']
                body = local_file(folder, ref['path']).read_text()
                chunks.append(f'\n## {spec["id"]}\n\n{body}')
                contributions.append({'producer': spec['id'], 'consumer': 'final-strategy',
                    'source_artifact': ref['path'], 'source_sha256': ref['sha256'],
                    'source_excerpt': body, 'consumer_excerpt': body, 'data_used': 'Entire actual output.',
                    'transformation': 'Verbatim assembly with source headings; no model synthesis claimed.',
                    'omissions': 'No independent market verification.', 'uncertainties': ['Fictional assumptions.']})
            corrections = guidance.correction_values(folder, state)
            if corrections:
                chunks.append('\n## Append-only correction notes (original outputs preserved)\n' +
                              '\n'.join(c['id'] + ': ' + c['corrected'] + ' — ' + c['reason'] for c in corrections))
            strategy = '\n'.join(chunks) + '\n'
            if synthesis:
                if not state.get('synthesis_started'):
                    raise ValueError('Use synthesis first to preserve actual synthesis inputs.')
                if load_json(local_file(folder, state['synthesis_started'])).get('corrections', []) != corrections:
                    raise ValueError('Corrections changed after synthesis preparation; use synthesis again to save the new input.')
                strategy = local_file(folder, 'inbox/final/strategy.md').read_text(encoding='utf-8')
                text(strategy, 'Codex strategy', 400000)
                for correction in guidance.correction_values(folder, state):
                    if correction['id'] not in strategy or correction['corrected'] not in strategy:
                        raise ValueError('Final synthesis must explicitly retain correction ID and corrected information: ' + correction['id'])
                if set(uses or {}) != set(state['records']):
                    raise ValueError('Final synthesis needs --uses STEP::EXCERPT for every output.')
                for contribution in contributions:
                    excerpt = text(uses[contribution['producer']], 'Final contribution excerpt', 200000)
                    if excerpt not in strategy:
                        raise ValueError('Final contribution excerpt is absent from the actual strategy.')
                    contribution.update(consumer_excerpt=excerpt, transformation='Codex-authored synthesis; full actual outputs preserved in synthesis input.')
            state['final'] = {'path': self.ref(state, 'strategy.md'), 'sha256': hashlib.sha256(strategy.encode()).hexdigest()}
            state['synthesis_ref'] = self.ref(state, 'synthesis-input.json')
            state['status'] = self.derive(state, plan)
            self.commit(folder, state, 'final_assembled', {'strategy.md': strategy,
                'synthesis-input.json': encoded({'brief_sha256': hashlib.sha256(encoded(state['brief'])).hexdigest(), 'contributions': contributions,
                    'outputs': {s: local_file(folder, r['output']['path']).read_text() for s, r in state['records'].items()}})})
        self.seal_run(project)
        self.export(project)
        return self.status(project)

    def report(self, project):
        status = self.status(project)
        lines = [f'# Project {project}', f'Status: {status["status"]}', status['objective'],
                 f'Actual recorded applications: {status["completed_steps"]}',
                 'Codex execution: ' + ('operator-submitted artifacts; see records.' if status['completed_steps'] else 'NONE; no methods applied.'),
                 'Next: ' + status['next_action'], '\nMissing information:']
        lines.extend('- ' + m for m in status['missing_information'])
        lines.append('\nWork order:')
        for spec in status['plan']['steps']:
            lines.append(f'- {spec["id"]}: {spec["path"]} | {spec["execution_status"]} | {spec["readiness"]}')
            if spec['authorization'].get('reason'):
                lines.append('  Permission: ' + spec['authorization']['reason'])
            lines.append('  Method scope: ' + spec['review']['classification'] + '; ' + spec['review']['reasoning_scope'])
        for clash in status['plan'].get('conflicts', []):
            lines.append('Conflict: ' + clash['explanation'])
        state = self.load(project)
        for step, record in state['records'].items():
            lines.extend([f'\nEvaluation {step}: ' + '; '.join(record['evaluation_findings']),
                          ('Incomplete: ' + '; '.join(record['incomplete_requirements'])).rstrip()])
        details = guidance.guidance(self, project, state, status['plan'])
        lines += ['\nReadiness: software=' + details['software_readiness']['state'] + '; commercial=UNVERIFIED',
                  'Checkpoint metadata: ' + details['method_readiness']['checkpoint_metadata'],
                  'Pending decisions: ' + json.dumps(details['method_readiness']['checkpoints'], ensure_ascii=False),
                  'Explicit evidence declarations: ' + json.dumps(details['evidence_readiness'], ensure_ascii=False),
                  'Authorization: ' + guidance.authorization(self, project, state, status['plan'])['state']]
        for step, path in status['artifact_paths'].items():
            lines.append('Actual output ' + step + ': ' + path)
        lines.append('Final export: ' + (status['export_directory'] or 'not created'))
        for c in details['corrections']:
            lines += ['Correction ' + c['id'] + ' by ' + c['by'] + ': ' + c['reason'],
                      'Original preserved: ' + c['artifact'] + ' SHA-256 ' + c['original_sha256'],
                      'Originally: ' + c['original'], 'Corrected information (operator assertion): ' + c['corrected'],
                      'Downstream review: ' + str(c['downstream_review_required']) + '; reauthorization: ' + str(c['reauthorization_required'])]
        lines.append('\nLimitations: bounded keyword discovery/conflict detection; no autonomous model execution, external integrations, independent quality assurance or commercial proof.')
        return '\n\n'.join(lines) + '\n'

    def materialize(self, project, state, target):
        """Build a Phase 5–6 compatible run without changing original evidence."""
        target.mkdir()
        for relative in state['files']:
            dest = target / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(local_file(self.folder(project), relative).read_bytes())
        plan = load_json(local_file(self.folder(project), state['plan_ref']))
        files = {'brief.json': state['brief'], 'design.json': self.design(state), 'plan.json': plan,
                 'authorization.json': {'authorization_id': state['authorization_id'], 'run_id': project}}
        if state['final']:
            statuses = {r['status'] for r in state['records'].values()}
            files['run.json'] = {'operator': 'Codex', 'external_actions': [], 'imported_code_executed': False,
                'status': 'FAIL' if 'FAIL' in statuses else 'BLOCKED' if 'BLOCKED' in statuses else 'PARTIAL' if 'PARTIAL' in statuses else 'PASS',
                'applications': [{'step': s['id'], 'record': state['record_refs'][s['id']]} for s in plan['steps']],
                'final_deliverable': state['final'], 'synthesis_input': {'path': state['synthesis_ref'],
                'sha256': state['files'][state['synthesis_ref']]}}
        for name, value in files.items():
            (target / name).write_bytes(encoded(value))

    def export(self, project):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            if state.get('export_revision') == state['revision'] - 1:
                self.validate(project)
                return str(folder / state['export_directory'])
            no_links(folder / 'deliverables')
            (folder / 'deliverables').mkdir(exist_ok=True)
            destination = folder / 'deliverables' / f'export-{state["revision"]+1:06d}'
            staging = folder / ('.export-' + uuid.uuid4().hex)
            staging.mkdir()
            try:
                (staging / 'summary.md').write_text(self.report(project))
                (staging / 'source-methods.json').write_bytes(encoded({'steps': self.plan(project, state)['steps']}))
                if state.get('corrections'):
                    (staging / 'corrections.json').write_bytes(encoded({'corrections': guidance.correction_values(folder, state)}))
                if state['final']:
                    (staging / 'strategy.md').write_bytes(local_file(folder, state['final']['path']).read_bytes())
                    supporting = staging / 'supporting'
                    supporting.mkdir()
                    for step, record in state['records'].items():
                        (supporting / f'{step}.md').write_bytes(local_file(folder, record['output']['path']).read_bytes())
                        for extra in record.get('additional_artifacts', []):
                            (supporting / f'{step}-{Path(extra["path"]).name}').write_bytes(local_file(folder, extra['path']).read_bytes())
                manifest = {str(p.relative_to(staging)): digest(p) for p in staging.rglob('*') if p.is_file()}
                (staging / 'manifest.json').write_bytes(encoded(manifest))
                os.rename(staging, destination)
                state['export_revision'] = state['revision']
                state['export_directory'] = str(destination.relative_to(folder))
                state['export_manifest'] = digest(destination / 'manifest.json')
                self.commit(folder, state, 'deliverables_exported')
            finally:
                if staging.exists():
                    shutil.rmtree(staging)
        return str(destination)

    def validate(self, project):
        state = self.load(project)
        folder = self.folder(project)
        if state.get('export_manifest'):
            manifest_path = local_file(folder, state['export_directory'] + '/manifest.json')
            if digest(manifest_path) != state['export_manifest']:
                raise ValueError('Deliverables manifest drift.')
            for name, expected in load_json(manifest_path).items():
                if digest(local_file(folder / state['export_directory'], name)) != expected:
                    raise ValueError('Deliverable changed: ' + name)
        result = {'status': 'PASS', 'revision': state['revision'], 'records': len(state['records']), 'execution': 'none' if not state['records'] else 'operator-submitted Codex evidence'}
        if state['final']:
            import tempfile
            # Existing checker replays discovery, exact review/source identities,
            # input/output hashes, handoffs, method excerpts and final contributions.
            with tempfile.TemporaryDirectory(prefix='workbench-check-') as scratch:
                target = Path(scratch) / 'run'
                # Post-final annotations are supplements, not edits to a sealed
                # historical run. Validate the original finalization snapshot.
                sealed = load_json(local_file(folder, str(Path(state['final']['path']).parent / 'state.json')))
                self.materialize(project, sealed, target)
                # Active grants bind the exact run directory. Validation uses an
                # existing immutable run export there; no active run is relocated.
                registered_run = folder / 'run'
                if registered_run.exists():
                    for p in target.rglob('*'):
                        if p.is_file() and digest(local_file(registered_run, str(p.relative_to(target)))) != digest(p):
                            raise ValueError('Run export drift.')
                    result['workflow'] = check_run(self.hub, registered_run, minimum=len(state['steps']))
                else:
                    result['workflow'] = {'status': 'NOT_EXPORTED', 'next': 'Use seal-run before historical workflow validation.'}
        return result

    def seal_run(self, project):
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            if not state['final']:
                raise ValueError('Complete recorded applications and finalize before sealing a run.')
            target = folder / 'run'
            if not target.exists():
                temporary = folder / ('.run-' + uuid.uuid4().hex)
                try:
                    self.materialize(project, state, temporary)
                    os.rename(temporary, target)
                finally:
                    if temporary.exists():
                        shutil.rmtree(temporary)
        return self.validate(project)

    def list(self):
        if not self.storage.exists():
            return []
        result = []
        for folder in sorted(self.storage.iterdir()):
            if TOKEN.fullmatch(folder.name):
                try:
                    state = self.status(folder.name)
                    result.append({k: state[k] for k in ('project_id', 'objective', 'status')})
                except (ValueError, OSError, KeyError, TypeError) as error:
                    result.append({'project_id': folder.name, 'status': 'FAILED', 'error': str(error)})
        return result
