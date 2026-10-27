"""Deterministic catalog retrieval and original planning templates. No executor."""
from collections import Counter
import hashlib
import html
import json
import math
from pathlib import Path
import re

from .config import CAPABILITIES, CONTEXT_FIELDS, GATES, STAGES, WORKFLOWS
from .discovery import TASKS, task_matches, subject_affinities, ambiguities
from .native_icp import native_skill_errors
from .skill_use import load_reviews, capability_status

ROOT = Path(__file__).resolve().parents[1]
STOP = set('i me my we our you your want need help please build create find make use using for a an the to of in and or with company companies skill skills gtm business businesses how can would like particular is are was be been this that these those it its us about from into then before after do does give get write draft plan design define improve show tell explain next week what'.split())
SAFETY = {
    'mode': 'planning_only', 'imported_skills_executed': False, 'external_actions': False,
    'activation_performed': False, 'accounts_connected_by_hub': False,
    'notice': 'This CLI performs discovery, planning, and review checks only. Codex can separately apply reviewed local Markdown in the conversation; tools and external actions need explicit authorization.',
}


def tokens(text):
    return re.findall(r'[a-z0-9]+', text.casefold())


def phrase_in(text, phrase):
    return bool(re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text, re.I))


def slug(row):
    return Path(row['path']).parent.name


def clean(value):
    """Render catalog text as data: no raw HTML, terminal controls, or table delimiters."""
    text = re.sub(r'[\x00-\x1f\x7f]', ' ', str(value))
    return html.escape(text, quote=False).replace('|', '\\|').replace('`', '\\`').replace('[', '\\[').replace(']', '\\]')


def validate_context(context):
    if not isinstance(context, dict) or context.get('fictional') is not True:
        raise ValueError('Context must be a JSON object with fictional: true. Use fictional, non-secret examples only.')
    if set(context) - set(CONTEXT_FIELDS) - {'fictional'}:
        raise ValueError('Unsupported context fields; do not include credentials, account IDs, or private datasets.')
    result = {}
    for field, value in context.items():
        if field == 'fictional':
            continue
        if field in ('company_size_min', 'company_size_max', 'volume'):
            if type(value) is not int or not 1 <= value <= 10000000:
                raise ValueError(field + ' must be a positive integer, not a boolean or string.')
        elif isinstance(value, list):
            if not 1 <= len(value) <= 20 or not all(isinstance(v, str) and 0 < len(v.strip()) <= 300 for v in value):
                raise ValueError(field + ' must contain 1–20 short nonempty strings.')
        elif not isinstance(value, str) or not 0 < len(value.strip()) <= 1000:
            raise ValueError(field + ' must be a nonempty string (maximum 1000 characters).')
        result[field] = value
    if all(key in result for key in ('company_size_min', 'company_size_max')) and result['company_size_min'] > result['company_size_max']:
        raise ValueError('Minimum employee count cannot exceed maximum employee count.')
    return result


class Hub:
    def __init__(self, root=ROOT):
        self.root = Path(root).resolve()
        source = json.loads((self.root / 'catalog/skills.json').read_text())
        if not isinstance(source, dict) or source.get('schema_version') != 2 or not isinstance(source.get('skills'), list) or not source['skills']:
            raise ValueError('A nonempty Phase 2 schema-version-2 catalog is required.')
        self.rows = source['skills']
        self.by_id, self.by_slug = {}, {}
        paths = set()
        for row in self.rows:
            required = {'id', 'name', 'path', 'description', 'category', 'content_hash', 'quality_classification',
                        'activation_status', 'activation_approval', 'dependencies', 'codex_cloud_compatibility',
                        'license', 'related_skill_ids', 'capability_tags', 'frontmatter', 'verification'}
            if not required <= set(row):
                raise ValueError('Incomplete catalog record; run the Phase 2 validator.')
            path = self.root / row['path']
            if path.is_symlink() or not path.resolve().is_relative_to(self.root / 'skills-library') or not path.is_file():
                raise ValueError('Catalog path must exist inside the inactive library: ' + row['id'])
            if row['id'] in self.by_id or row['path'] in paths or slug(row) in self.by_slug:
                raise ValueError('Duplicate catalog ID, canonical path, or ambiguous slug.')
            if hashlib.sha256(path.read_bytes()).hexdigest() != row['content_hash']['value']:
                raise ValueError('Catalog hash mismatch: ' + row['id'])
            if row['activation_status'] != 'inactive' or row['activation_approval'] is not None:
                raise ValueError('Preserve the catalog installation snapshot; instruction-use reviews belong in the separate overlay.')
            self.by_id[row['id']] = row
            self.by_slug[slug(row)] = row
            paths.add(row['path'])
        actual = {str(path.relative_to(self.root)) for path in (self.root / 'skills-library').rglob('SKILL.md')}
        if actual != paths:
            raise ValueError('Catalog/filesystem coverage differs; run the Phase 2 validator.')
        for row in self.rows:
            if not set(row['related_skill_ids']) <= self.by_id.keys():
                raise ValueError('Unresolved related-skill ID.')
        native_errors = native_skill_errors(self.root)
        if native_errors:
            raise ValueError('; '.join(native_errors))
        self.skill_use_reviews = load_reviews(self.root, self.rows)
        self.docs = {row['id']: tokens(' '.join([row['name'], slug(row), row['description'] or '', row['category'], *row['capability_tags']])) for row in self.rows}
        self.df = Counter(term for words in self.docs.values() for term in set(words))
        self.average_length = sum(map(len, self.docs.values())) / len(self.rows)
        self.learning = json.loads((self.root / 'hub/learning_paths.json').read_text())
        for track in self.learning['tracks']:
            for module in track['modules']:
                if not set(module['skills']) <= self.by_slug.keys():
                    raise ValueError('Learning module references an unknown skill.')
        for _, _, preferred in TASKS.values():
            if not set(preferred) <= self.by_slug.keys():
                raise ValueError('Discovery task references an unknown skill.')
        for _, _, _, preferred in CAPABILITIES.values():
            if not set(preferred) <= self.by_slug.keys():
                raise ValueError('Task taxonomy references an unknown skill.')

    def interpret(self, request, discovery_version=2):
        if not isinstance(request, str) or not request.strip() or len(request) > 2000:
            raise ValueError('Describe a task in 1–2000 characters.')
        from .contradictions import conflicts
        if type(discovery_version) is not int or discovery_version not in {1, 2}:
            raise ValueError('Unsupported discovery version.')
        clashes = conflicts(request) or (ambiguities(request) if discovery_version >= 2 else [])
        if clashes:
            return {'request': request.strip(), 'primary_intent': None, 'capabilities': {},
                    'task_facets': {}, 'constraints': [], 'conflicts': clashes,
                    'method': 'Bounded explicit requirement conflicts; clarification required before retrieval.'}
        text = request.strip().casefold()
        hits = {key: [phrase for phrase in config[1] if phrase_in(text, phrase)]
                for key, config in CAPABILITIES.items()}
        hits = {key: phrases for key, phrases in hits.items() if phrases}
        facets = task_matches(request, discovery_version)
        for key, evidence in facets.items():
            capability = TASKS[key][0]
            hits.setdefault(capability, []).extend(evidence)
        if 'campaign-diagnosis' in facets:
            primary = 'analytics'
        elif 'analytics' in hits and re.search(r'underperform|analy[sz]|performance|reply rate|replies dropped', text):
            primary = 'analytics'
        elif 'controlled-test' in facets:
            primary = 'analytics'
        elif 'revenue-process' in facets:
            primary = 'crm'
        elif 'service' in hits or 'pricing' in hits:
            primary = 'service'
        elif 'enrichment' in hits or 'clay' in hits:
            primary = 'enrichment'
        elif 'deliverability' in hits:
            primary = 'deliverability'
        elif 'paid' in hits:
            primary = 'paid'
        elif 'content' in hits:
            primary = 'content'
        elif 'sequence' in hits:
            primary = 'outbound'
        elif 'hiring' in hits:
            primary = 'hiring'
        elif 'crm' in hits:
            primary = 'crm'
        elif 'quality' in hits:
            primary = 'quality'
        elif 'mcp' in hits:
            primary = 'mcp'
        elif any(key in hits for key in ('icp', 'persona', 'market', 'offer')):
            primary = 'icp'
        elif 'prospecting' in hits or 'signals' in hits:
            primary = 'hiring' if 'signals' in hits else 'outbound'
        else:
            primary = None
        constraints = []
        if re.search(r'without paid|no paid|offline|no api|without api|without credentials|free only', text):
            constraints.append('Prefer low-dependency study references; no external execution is available in this hub.')
        return {'request': request.strip(), 'primary_intent': primary, 'capabilities': hits, 'task_facets': facets,
                'constraints': constraints, 'method': 'Deterministic task facets, workflow vocabulary and catalog metadata; no model or semantic embeddings.'}

    def dependencies(self, row):
        deps = row['dependencies']
        refs = deps.get('local_references', [])
        missing = [ref['target'] for ref in refs if ref['status'] == 'missing_companion']
        unresolved = [ref['target'] for ref in refs if ref['status'] in ('external_or_placeholder_path', 'outside_checkout')]
        return {'service_mentions': [v['name'] for v in deps.get('service_mentions', [])],
                'environment_variable_names': deps.get('environment_variable_names', []),
                'mcp_tools': deps.get('mcp_tool_mentions', []), 'missing_companions': missing,
                'unresolved_paths': unresolved,
                'unresolved_skill_or_route_references': [v['slug'] for v in deps.get('subskill_references', []) if v['status'] != 'present_inactive_unreviewed'],
                'runtime_tool_evidence': deps.get('runtime_tool_evidence', []),
                'connection_status': 'Not connected by this hub; mentions may be optional or examples.'}

    def describe(self, row):
        signals = row.get('quality_signals', {})
        use = self.skill_use_reviews[row['id']]
        allowed = use['instruction_application']['decision'] == 'approved'
        return {'id': row['id'], 'slug': slug(row), 'name': row['name'], 'category': row['category'],
                'description': row['description'], 'path': row['path'],
                'quality': row['quality_classification'], 'resource_type': row['resource_type'],
                'compatibility': row['codex_cloud_compatibility']['assessment'],
                'activation_status': 'inactive',
                'readiness': ('Reviewed fictional-text Markdown application in Codex is approved; code/tools and external actions are not approved.' if allowed
                              else 'Individual Markdown-use review required; code/tools and external actions are not approved.'),
                'instruction_use': {'classification': use['classification'], 'reasoning_scope': use['reasoning_scope'],
                                    'required_resources': use['required_resources'], 'notes': use['notes'],
                                    'capabilities': capability_status(use)},
                'inputs_evidence': signals.get('inputs', [])[:4],
                'dependencies': self.dependencies(row), 'license_status': row['license']['redistribution_permission'],
                'source_status': row['provenance_status'],
                'alternatives_and_complements': [{'id': key, 'name': self.by_id[key]['name'], 'relationship': 'Related in Phase 2; inspect documented differences, not necessarily interchangeable.'} for key in row['related_skill_ids'][:5]]}

    def discover(self, request, limit=5, capabilities=None, diversify=True, discovery_version=2):
        if type(limit) is not int or not 1 <= limit <= 20:
            raise ValueError('Result limit must be between 1 and 20.')
        interpretation = self.interpret(request, discovery_version)
        if interpretation.get('conflicts'):
            message = 'Clarification needed: ' + ' '.join(c['explanation'] for c in interpretation['conflicts'])
            return {'kind': 'discovery', 'interpretation': interpretation, 'catalog_size': len(self.rows),
                    'status': 'clarification_needed', 'results': [], 'deferred_overlaps': [],
                    'next_action': message, 'safety': dict(SAFETY)}
        intent_keys = list(interpretation['capabilities']) if capabilities is None else list(capabilities)
        primary_keys = {'outbound': ['sequence', 'messaging'], 'enrichment': ['clay'] if 'clay' in intent_keys else ['enrichment']}.get(interpretation['primary_intent'], [interpretation['primary_intent']])
        if any(key not in CAPABILITIES for key in intent_keys):
            raise ValueError('Unknown planning capability.')
        query_words = set(tokens(request)) - STOP
        direct = request.strip().casefold()
        results = []
        affinities = subject_affinities(interpretation['task_facets'], discovery_version) if capabilities is None else {}
        for row in self.rows:
            score, why, matched = 0.0, [], []
            overlap_protected = False
            if slug(row) in affinities:
                score, task, overlap_protected = affinities[slug(row)]
                matched = [TASKS[k][0] for k in interpretation['task_facets'] if slug(row) in TASKS[k][2]]
                if discovery_version >= 2 and slug(row) == 'spam-word-checker' and 'email-copy' in interpretation['task_facets']:
                    matched.append('messaging')
                    why.append('Required copy-screening companion for campaign-copywriting; discovery grants no permission.')
                why.append(f'Task-specific method: {task}; evidence: ' + ', '.join(interpretation['task_facets'][task]) + f' (+{score} points).')
            for key in ([] if affinities else intent_keys):
                title, _, categories, preferred = CAPABILITIES[key]
                affinity = 0
                if slug(row) in preferred:
                    affinity = 32 - 3 * preferred.index(slug(row))
                elif row['category'] in categories or key in row['capability_tags']:
                    affinity = 10
                if affinity:
                    weight = 2 if capabilities is None and key in primary_keys else 1
                    score += affinity * weight
                    matched.append(key)
                    why.append(f'{title}: +{affinity * weight} task-association points from catalog subject/category' + (' (primary intent).' if weight == 2 else '.'))
            exact = direct in (row['id'].casefold(), slug(row).casefold(), row['name'].casefold())
            if exact:
                score += 500
                why.append('Exact stable ID, slug, or skill name match.')
            if capabilities is not None and not matched:
                continue
            words = self.docs[row['id']]
            freq = Counter(words)
            useful = {word for word in query_words & freq.keys() if self.df[word] / len(self.rows) < .35}
            lexical = 0.0
            if useful and (matched or exact or len(useful) >= 2 or len(query_words) == 1):
                for word in useful:
                    idf = math.log(1 + (len(self.rows) - self.df[word] + .5) / (self.df[word] + .5))
                    lexical += idf * freq[word] * 2.2 / (freq[word] + 1.2 * (.25 + .75 * len(words) / self.average_length))
                score += min(lexical, 18)
                why.append('Metadata evidence: ' + ', '.join(sorted(useful)) + ' (BM25 relevance, capped at 18 points).')
            title_words = set(tokens(row['name'] + ' ' + slug(row))) - STOP
            strong_lexical = lexical >= 6 and len(useful) >= 2 and bool(useful & title_words)
            if not (matched or exact or strong_lexical):
                continue
            # A metadata-only alternative needs substantial evidence and must not
            # pad a focused task with distant matches. Broad workflow associations
            # are kept only when no narrower task was recognized.
            rare_title_matches = {word for word in useful & title_words if self.df[word] / len(self.rows) < .1}
            if affinities and not matched and not exact and not (lexical >= 8 and len(rare_title_matches) >= 2):
                continue
            # Readiness informs ordering within relevant candidates; never substitutes for relevance.
            quality_adjustment = {'complete_reference': 3, 'external_reference_only': -5, 'missing_dependencies': -3, 'requires_review': 0}[row['quality_classification']]
            score += quality_adjustment
            if quality_adjustment:
                why.append(f"Documentation adjustment {quality_adjustment:+}: {row['quality_classification']}; no execution approval implied.")
            if interpretation['constraints'] and (self.dependencies(row)['missing_companions'] or row['quality_classification'] == 'external_reference_only'):
                score -= 4
                why.append('Reduced for explicit low-dependency preference; external gaps remain visible.')
            # An explicit Clay request must expose Clay references even though they are pointers.
            if 'clay' in intent_keys and row['category'] == 'clay-workflows':
                score += 18
                why.append('Explicit Clay preference: retain provider-specific pointers with their limitations.')
            if capabilities is None:
                review = self.skill_use_reviews[row['id']]
                adjustment = {'local_complete': 4, 'missing_resources': -8, 'installation_pointer': -10,
                              'external_access_required': -6, 'local_tools_required': -5}[review['classification']]
                if interpretation['constraints'] and review['classification'] != 'local_complete':
                    adjustment -= 10
                score += adjustment
                why.append(f'Current-hash usability review: {review["classification"]} ({adjustment:+}); scope {review["reasoning_scope"]}. No execution approval implied.')
            results.append({**self.describe(row), 'score': round(score, 3), 'matched_capabilities': matched, 'why': why,
                            'overlap_protected': overlap_protected})
        results.sort(key=lambda row: (-row['score'], row['id']))
        # Collapse only proven same-resource identities; keep functional alternatives visible.
        selected, deferred, identities = [], [], set()
        for result in results:
            original = self.by_id[result['id']]
            source = original.get('original_source_url') or ''
            identity = ('hash', original['content_hash']['value'])
            source_key = ('source', source.rstrip('/').casefold()) if source and source.rstrip('/').rsplit('/', 1)[-1] != 'skills' else None
            if identity in identities or source_key and source_key in identities:
                deferred.append({'id': result['id'], 'reason': 'Same content or specific resource URL as a higher-ranked result; not deleted.'})
                continue
            identities.add(identity)
            if source_key:
                identities.add(source_key)
            # Prefer coverage of different capabilities before repeating related variants.
            redundant = diversify and not result['overlap_protected'] and any(result['id'] in self.by_id[chosen['id']]['related_skill_ids'] and set(result['matched_capabilities']) == set(chosen['matched_capabilities']) for chosen in selected)
            if redundant:
                deferred.append({'id': result['id'], 'reason': 'Functional overlap; shown as a related alternative rather than a redundant top recommendation.'})
            else:
                selected.append(result)
        chosen = selected[:limit]
        # If only overlapping resources exist, return the best one with related alternatives, not padded duplicates.
        return {'kind': 'discovery', 'interpretation': interpretation, 'catalog_size': len(self.rows),
                'status': 'matched' if chosen else 'no_match', 'results': chosen, 'deferred_overlaps': deferred,
                'next_action': 'Review the inactive references and their evidence.' if chosen else 'No confident local match. Try a concrete GTM task, provider, skill name, or stable ID.',
                'safety': dict(SAFETY)}

    def plan(self, request, context=None):
        interpretation = self.interpret(request)
        if interpretation.get('conflicts'):
            return {'kind': 'plan', 'status': 'clarification_needed', 'interpretation': interpretation,
                    'steps': [], 'message': 'Clarify conflicting requirements: ' + ' '.join(c['explanation'] for c in interpretation['conflicts']),
                    'safety': dict(SAFETY)}
        chosen_workflow = interpretation['primary_intent']
        if context is None:
            context = {}
        else:
            context = validate_context(context)
        if chosen_workflow not in WORKFLOWS:
            return {'kind': 'plan', 'status': 'unsupported_task', 'interpretation': interpretation, 'steps': [],
                    'message': 'No supported workflow template fits. Use discover for reference browsing or narrow the GTM objective.', 'safety': dict(SAFETY)}
        inferred = {}
        if (re.search(r'\bUS\b', request) or re.search(r'\bUnited States\b', request, re.I)) and 'target_geography' not in context:
            inferred['target_geography'] = 'US (from request)'
        if re.search(r'mid[- ]market', request, re.I):
            interpretation['constraints'].append('Mid-market has no assumed employee bounds: supply minimum and maximum.')
        known = {**inferred, **context}
        steps, used, missing_all = [], set(), set()
        for key in WORKFLOWS[chosen_workflow]:
            title, capability, objective, fields, artifact, checkpoint = STAGES[key]
            if key == 'signals' and 'hiring' in interpretation['capabilities']:
                capability = 'hiring'
            if key == 'enrichment' and 'clay' in interpretation['capabilities']:
                capability = 'clay'
            discovery = self.discover(request, limit=20, capabilities=[capability], diversify=False)
            candidates = [r for r in discovery['results'] if r['id'] not in used]
            recommended = candidates[0] if candidates else None
            if recommended:
                used.add(recommended['id'])
            supporting = []
            companion_capability = {'quality': 'verification', 'analytics': 'experiments'}.get(key)
            if companion_capability:
                companions = self.discover(request, limit=20, capabilities=[companion_capability], diversify=False)['results']
                supporting = [candidate for candidate in companions if candidate['id'] not in used][:1]
                used.update(candidate['id'] for candidate in supporting)
            missing = [field for field in fields if field not in known]
            missing_all.update(missing)
            limitations = [checkpoint, 'Planning template is original hub logic, not execution of the linked skill.']
            if recommended:
                limitations += [recommended['readiness'], 'License/provenance: ' + recommended['license_status'] + '.']
                if recommended['quality'] == 'external_reference_only':
                    limitations.append('Pointer only: operational instructions are not bundled; do not treat this as runnable.')
            steps.append({'number': len(steps) + 1, 'stage': key, 'title': title, 'objective': objective,
                          'recommended_skill': recommended, 'supporting_references': supporting,
                          'required_inputs': {field: known.get(field) for field in fields},
                          'missing_inputs': missing, 'expected_output': artifact, 'quality_checkpoint': checkpoint,
                          'dependencies': recommended['dependencies'] if recommended else None,
                          'risks_or_limitations': limitations,
                          'fictional_demonstration': 'Yes: an original paper/table exercise, not an imported skill run.',
                          'external_execution': 'Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.',
                          'execution_status': 'not_executed'})
            if chosen_workflow == 'outbound':
                preparation = []
                if key == 'quality':
                    preparation = [
                        {'id': 'icp_fit', 'objective': 'Check country, industry, employee bounds, exclusions, and unknowns against the agreed ICP.'},
                        {'id': 'contact_data_quality', 'objective': 'Validate identifiers/required fields; flag duplicate contacts without merging or deleting.'},
                        {'id': 'email_verification', 'objective': 'Separate verification step: verify email status using a separately approved provider; hold unknown/invalid addresses.'},
                    ]
                elif key == 'messaging':
                    preparation = [{'id': 'campaign_copy_review', 'objective': 'Human review of claims, evidence, personalization, suppression/opt-out requirements, and tone before any sending.'}]
                elif key == 'sequence':
                    preparation = [{'id': 'human_external_action_approval', 'objective': 'Show exact recipients, copy, schedule, account scope, and costs; obtain human approval before any future upload or send.'}]
                steps[-1]['preparation_steps'] = [{**item, 'status': 'not_executed', 'real_execution_approval_required': True} for item in preparation]
        return {'kind': 'plan', 'status': 'planned', 'interpretation': interpretation, 'workflow': chosen_workflow,
                'local_capabilities': ['catalog discovery', 'explainable ranking', 'workflow templates', 'learning paths', 'review checklists'],
                'known_context': known, 'missing_information': [{'field': key, 'question': CONTEXT_FIELDS[key]} for key in sorted(missing_all)],
                'steps': steps, 'eventual_execution': ['Resolve missing inputs and provenance/license gaps.', 'Review companions, tool scopes, costs, and Codex adaptation.', 'Approve and run a fictional test in a separate execution task.', 'Explicitly approve a selected tested revision and any real external actions.'],
                'operation_states': {'planning': 'Local planning only.', 'preparing': 'Proposed artifact and quality-check steps; not executed.', 'sending': 'Unsupported by this hub; requires separately reviewed tools and explicit human approval.'},
                'safety': dict(SAFETY)}

    def learn(self, track_id=None):
        tracks = [t for t in self.learning['tracks'] if track_id is None or t['id'] == track_id]
        if not tracks:
            raise ValueError('Unknown track. Run learn without --track to list all five.')
        return {'kind': 'learning', 'tracks': [{**track, 'modules': [{**module, 'recommended_skills': [self.describe(self.by_slug[s]) for s in module['skills']]} for module in track['modules']]} for track in tracks], 'safety': dict(SAFETY)}

    def review(self, identifier, packet=None):
        row = self.by_id.get(identifier) or self.by_slug.get(identifier)
        if row is None:
            raise ValueError('Unknown skill ID/slug. Use discover or browse first.')
        if packet is None:
            packet = {'skill_id': row['id'], 'content_hash': row['content_hash']['value'], 'gates': {key: {'status': 'pending', 'evidence': None} for key in GATES}}
        if not isinstance(packet, dict) or set(packet) != {'skill_id', 'content_hash', 'gates'}:
            raise ValueError('Review packet must have exactly skill_id, content_hash, and gates.')
        if packet['skill_id'] != row['id'] or packet['content_hash'] != row['content_hash']['value']:
            raise ValueError('Review must reference this exact skill and current content hash.')
        if not isinstance(packet['gates'], dict) or set(packet['gates']) != set(GATES):
            raise ValueError('Review packet must include every required gate.')
        blockers = []
        for key, gate in packet['gates'].items():
            if not isinstance(gate, dict) or set(gate) != {'status', 'evidence'} or gate['status'] not in ('pending', 'passed', 'failed'):
                raise ValueError('Invalid gate structure/status: ' + key)
            if gate['status'] != 'passed' or not isinstance(gate['evidence'], str) or not gate['evidence'].strip():
                blockers.append(key)
        # A self-attested packet cannot erase catalog blockers or grant execution.
        if row['license']['redistribution_permission'] != 'verified':
            blockers.append('catalog_license_unverified')
        if row['provenance_status'] != 'verified':
            blockers.append('catalog_provenance_unverified')
        if self.dependencies(row)['missing_companions'] or self.dependencies(row)['unresolved_paths']:
            blockers.append('catalog_companion_paths_unresolved')
        return {'kind': 'review', 'skill': self.describe(row), 'packet': packet, 'blockers': blockers,
                'review_scope': 'Legacy code/installation/distribution review; not the decision for private Markdown application.',
                'instruction_use': self.describe(row)['instruction_use'],
                'status': 'blocked' if blockers else 'ready_for_separate_human_activation_decision',
                'notice': 'Evidence is self-reported. These legacy gates do not decide local Markdown use; see instruction_use or skill-use. This command never grants permission, changes state, copies files, installs, or activates.',
                'safety': dict(SAFETY)}

    def demo(self):
        scenario = json.loads((self.root / 'examples/fictional-saas.json').read_text())
        validate_context(scenario['context'])
        plan = self.plan(scenario['request'], scenario['context'])
        return {'kind': 'demo', 'request': scenario['request'], 'fictional_inputs': scenario['context'],
                'discovery': self.discover(scenario['request']), 'plan': plan,
                'sample_outputs': scenario['expected_examples'],
                'example_notice': 'Sample artifacts are authored fictional examples, not prospect research, measured results, enrichment, or imported skill execution.',
                'safety': dict(SAFETY)}


def markdown(result):
    """Human-readable output. JSON preserves complete evidence and dependency details."""
    lines = ['# GTM Skills Hub', '', SAFETY['notice'], '']

    def skill(row, heading='Recommended reference'):
        deps = row['dependencies']
        lines.extend([f"### {heading}: {clean(row['name'])}", '',
                      f"`{row['id']}` · {clean(row['category'])} · inactive", '',
                      clean(row['description'] or 'Description unknown.'), '',
                      f"Quality: **{row['quality']}**. Codex: **{row['compatibility']}**. License: **{row['license_status']}**.",
                      'Readiness: ' + row['readiness'], 'Reference: `' + row['path'] + '`', ''])
        if row.get('why'):
            lines.append('Selection reasons: ' + clean(' '.join(row['why'])))
        inputs = row['inputs_evidence']
        lines.append('Input evidence: ' + (clean(' / '.join(e['text'] for e in inputs)) if inputs else 'No reliable input section extracted; inspect the original reference.'))
        lines.append('Service mentions: ' + clean(', '.join(deps['service_mentions']) or 'None detected; not proof of no requirements.'))
        lines.append('Missing companions: ' + clean(', '.join(deps['missing_companions']) or 'None detected.'))
        lines.append('Unresolved external paths: ' + clean(', '.join(deps['unresolved_paths']) or 'None detected.'))
        lines.append('Tool/environment names: ' + clean(', '.join(deps['environment_variable_names'] + deps['mcp_tools']) or 'See full JSON for runtime-tool evidence.'))
        lines.append(deps['connection_status'])
        lines.append('Alternatives/complements: ' + clean('; '.join(f"{r['name']} ({r['id']})" for r in row['alternatives_and_complements']) or 'None cataloged.'))
        lines.append('')

    kind = result['kind']
    if kind == 'discovery':
        lines += ['Request: ' + clean(result['interpretation']['request']), '', 'Intent: ' + clean(result['interpretation']['primary_intent'] or 'No supported intent identified'), '']
        for row in result['results']:
            skill(row, f"Score {row['score']}")
        lines += [result['next_action'], '', 'Overlapping variants may be deferred; no resources are removed. Use JSON to inspect complete evidence and deferred IDs.']
    elif kind == 'plan':
        if result['status'] != 'planned':
            lines.append(result['message'])
        else:
            lines += ['Request: ' + clean(result['interpretation']['request']), '', '**Plan only — no step executed.**', '',
                      'Missing information: ' + clean('; '.join(v['question'] for v in result['missing_information']) or 'None for this planning template.'),
                      'Constraints: ' + clean('; '.join(result['interpretation']['constraints']) or 'No additional constraints extracted.'), '']
            for step in result['steps']:
                lines += [f"## {step['number']}. {step['title']}", '', step['objective'], '',
                          'Inputs: ' + clean(json.dumps(step['required_inputs'], ensure_ascii=False)),
                          'Expected output: ' + step['expected_output'], 'Quality checkpoint: ' + step['quality_checkpoint'],
                          'Fictional demonstration: ' + step['fictional_demonstration'],
                          'Real execution: ' + step['external_execution'], 'Status: not executed.', '']
                lines += ['Risks/limitations: ' + clean(' '.join(step['risks_or_limitations'])), '']
                for check in step.get('preparation_steps', []):
                    lines += ['- Separate preparation step **' + check['id'] + '**: ' + check['objective'] + ' Status: not executed; real execution requires approval.']
                if step.get('preparation_steps'):
                    lines.append('')
                if step['recommended_skill']:
                    skill(step['recommended_skill'])
                else:
                    lines += ['**Gap:** no distinct catalog reference matched this step.', '']
                for companion in step['supporting_references']:
                    skill(companion, 'Supporting reference')
            lines += ['## Planning, preparing, and sending', '', clean(json.dumps(result['operation_states'])), '', '## Eventual execution (separate approval)', ''] + [f'{i}. {line}' for i, line in enumerate(result['eventual_execution'], 1)]
    elif kind == 'learning':
        for track in result['tracks']:
            lines += [f"## {clean(track['title'])} ({track['id']})", '', clean(track['description']), '']
            for module in track['modules']:
                lines += ['### ' + clean(module['title']), '', 'Exercise: ' + clean(module['exercise']), 'Outcome: ' + clean(module['outcome']), 'Scope/gap: ' + clean(module['scope']), '']
                for row in module['recommended_skills']:
                    lines.append(f"- {clean(row['name'])} (`{row['id']}`): {row['quality']}; inactive.")
                lines.append('')
    elif kind == 'review':
        skill(result['skill'])
        lines += [result['review_scope'], 'Direct Markdown application: ' + result['instruction_use']['capabilities']['instruction_application'], '']
        lines += ['## Review gates', ''] + [f"- {key}: {gate['status']}" for key, gate in result['packet']['gates'].items()]
        lines += ['', 'Status: **' + result['status'] + '**', 'Blockers: ' + ', '.join(result['blockers']), result['notice']]
    elif kind == 'demo':
        lines += ['## Fictional SaaS demonstration', '', result['example_notice'], '',
                  'Sample inputs: ' + clean(json.dumps(result['fictional_inputs'], ensure_ascii=False)), '',
                  '## Discovery results', '']
        lines.append(markdown(result['discovery']).replace('# GTM Skills Hub', '', 1))
        lines += ['', '## Generated workflow', '', markdown(result['plan']).replace('# GTM Skills Hub', '', 1),
                  '', '## Authored expected examples (not execution results)', '']
        for stage, artifact in result['sample_outputs'].items():
            lines += ['- ' + clean(stage) + ': ' + clean(json.dumps(artifact, ensure_ascii=False))]
    return '\n'.join(lines) + '\n'
