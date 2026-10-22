"""Independent fictional ICP adapter and a fail-closed local execution gate.

Markdown is never executed. Repository code/configuration is the trust boundary,
not a sandbox against an attacker who can rewrite that code/configuration.
"""
import hashlib
import json
from pathlib import Path
import re

ADAPTER_ID = 'fictional-icp-v1'
SCHEMA_ID = 'fictional-icp-input-v1'
REQUIRED = {'fictional', 'company', 'product_capabilities', 'customer_problems', 'target_countries',
            'industries', 'employee_range', 'buyer_roles', 'buying_signals', 'monthly_budget_usd',
            'exclusions', 'value_proposition', 'segments'}


def adapter_hash():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def text(value, field):
    if not isinstance(value, str) or not value.strip() or len(value) > 1000 or any(ord(c) < 32 for c in value):
        raise ValueError(field + ' must be nonempty plain text of at most 1000 characters.')


def strings(value, field):
    if not isinstance(value, list) or not 1 <= len(value) <= 20:
        raise ValueError(field + ' must be a list of 1–20 values.')
    for item in value:
        text(item, field)
    if len(set(value)) != len(value):
        raise ValueError(field + ' contains duplicates.')


def bounds(value, field):
    if not isinstance(value, dict) or set(value) != {'min', 'max'} or any(type(v) is not int or not 1 <= v <= 10000000 for v in value.values()) or value['min'] > value['max']:
        raise ValueError(field + ' requires positive integer min/max values with min <= max.')


def validate_input(data):
    if not isinstance(data, dict) or data.get('fictional') is not True:
        raise ValueError('Use a fictional JSON object with fictional: true. Real customer data is outside this pilot.')
    if set(data) - REQUIRED - {'existing_customer_evidence'}:
        raise ValueError('Unsupported input fields; do not include credentials, commands, or real account data.')
    missing = sorted(REQUIRED - set(data))
    if missing:
        return missing
    for key in ('company', 'value_proposition'):
        text(data[key], key)
    for key in ('product_capabilities', 'customer_problems', 'target_countries', 'industries', 'buying_signals', 'exclusions'):
        strings(data[key], key)
    if not all(re.fullmatch('[A-Z]{2}', country) for country in data['target_countries']):
        raise ValueError('target_countries must use two-letter uppercase country codes.')
    bounds(data['employee_range'], 'employee_range')
    bounds(data['monthly_budget_usd'], 'monthly_budget_usd')
    roles = data['buyer_roles']
    if not isinstance(roles, list) or not 1 <= len(roles) <= 10:
        raise ValueError('buyer_roles requires 1–10 role objects.')
    role_ids = set()
    for role in roles:
        if not isinstance(role, dict) or set(role) != {'id', 'title', 'kpi'}:
            raise ValueError('Each buyer role requires id, title, and kpi.')
        for key in role:
            text(role[key], 'buyer_roles.' + key)
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', role['id']) or role['id'] in role_ids:
            raise ValueError('Buyer role IDs must be unique slugs.')
        role_ids.add(role['id'])
    if not isinstance(data['segments'], list) or not 3 <= len(data['segments']) <= 5:
        raise ValueError('segments requires 3–5 explicitly fictional segment hypotheses.')
    seen = set()
    for segment in data['segments']:
        fields = {'id', 'label', 'industry', 'country', 'employees', 'needs', 'pains', 'buyer_role_ids', 'triggers', 'monthly_budget_usd'}
        if not isinstance(segment, dict) or set(segment) != fields:
            raise ValueError('A segment must contain exactly the documented fields.')
        for key in ('id', 'label', 'industry', 'country'):
            text(segment[key], 'segment.' + key)
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', segment['id']) or segment['id'] in seen:
            raise ValueError('Segment IDs must be unique slugs.')
        seen.add(segment['id'])
        if not re.fullmatch('[A-Z]{2}', segment['country']):
            raise ValueError('Segment country must use a two-letter uppercase code.')
        for key in ('needs', 'pains', 'buyer_role_ids', 'triggers'):
            strings(segment[key], 'segment.' + key)
        if not set(segment['buyer_role_ids']) <= role_ids:
            raise ValueError('Segment buyer roles do not resolve.')
        bounds(segment['employees'], 'segment.employees')
        bounds(segment['monthly_budget_usd'], 'segment.monthly_budget_usd')
    if data.get('existing_customer_evidence') is not None:
        text(data['existing_customer_evidence'], 'existing_customer_evidence')
    return []


def overlap(left, right):
    low, high = max(left['min'], right['min']), min(left['max'], right['max'])
    return {'min': low, 'max': high} if low <= high else None


def independent_icp(data):
    """Compute an original exercise from supplied fiction; no model, tools, or Markdown."""
    missing = validate_input(data)
    result = {'kind': 'icp_pilot', 'mode': 'independent_fictional_demonstration',
              'original_skill_executed': False, 'imported_skill_activated': False, 'external_actions': False,
              'adapter_id': ADAPTER_ID, 'adapter_sha256': adapter_hash(), 'input_schema': SCHEMA_ID,
              'notice': 'Independent deterministic demonstration from fictional supplied inputs. Not execution or validation of the original icp-definer skill.'}
    if missing:
        return {**result, 'status': 'needs_input', 'missing_inputs': missing,
                'next_step': 'Supply these named fields using examples/harborops-icp-pilot.json as the schema example.', 'hypotheses': []}
    role_map = {role['id']: role for role in data['buyer_roles']}
    hypotheses = []
    for segment in data['segments']:
        employee_range = overlap(segment['employees'], data['employee_range'])
        budget = overlap(segment['monthly_budget_usd'], data['monthly_budget_usd'])
        checks = {'geography': segment['country'] in data['target_countries'],
                  'industry': segment['industry'] in data['industries'],
                  'employee_range': employee_range is not None, 'budget_overlap': budget is not None}
        supported = sorted(set(segment['needs']) & set(data['product_capabilities']))
        pains = sorted(set(segment['pains']) & set(data['customer_problems']))
        triggers = sorted(set(segment['triggers']) & set(data['buying_signals']))
        hypotheses.append({'id': segment['id'], 'label': segment['label'],
                           'eligibility': 'hypothesis_matches_supplied_filters' if all(checks.values()) else 'exclude_by_supplied_filters',
                           'fit_checks': checks, 'firmographic_filters': {'industry': segment['industry'], 'country': segment['country'], 'employees': employee_range},
                           'buyer_personas': [role_map[key] for key in segment['buyer_role_ids']],
                           'pain_points': pains, 'supported_product_capabilities': supported,
                           'buying_signals': triggers, 'monthly_budget_assumption_usd': budget,
                           'uncovered_needs': sorted(set(segment['needs']) - set(supported)),
                           'exclusions': list(data['exclusions']), 'value_proposition_hypothesis': data['value_proposition'],
                           'coverage_points': len(supported) + len(pains) + len(triggers),
                           'scoring_note': 'Simple count of supplied matching capabilities, pains, and triggers; not market attractiveness, purchase probability, or the original skill scoring method.',
                           'assumptions_requiring_validation': ['All company/segment information is fictional.', 'Budget and buyer authority are not verified.', 'Pain, trigger relevance, and willingness to pay need real evidence before commercial use.', 'No market-size, contact-count, tool-stack, or measured ROI claim is established.']})
    hypotheses.sort(key=lambda item: (not all(item['fit_checks'].values()), -item['coverage_points'], item['id']))
    checks = {'at_least_three_hypotheses': len(hypotheses) >= 3,
              'buyer_roles_resolve': all(item['buyer_personas'] for item in hypotheses),
              'no_uncovered_needs_in_shortlist': all(not item['uncovered_needs'] for item in hypotheses[:2]),
              'shortlist_matches_filters': all(all(item['fit_checks'].values()) for item in hypotheses[:2]),
              'exclusions_present': all(bool(item['exclusions']) for item in hypotheses),
              'assumptions_labeled': all(item['assumptions_requiring_validation'] for item in hypotheses)}
    return {**result, 'status': 'demonstration_complete', 'company': data['company'],
            'input_sha256': hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
            'inputs_used': data, 'missing_inputs': [], 'hypotheses': hypotheses,
            'shortlist_ids': [item['id'] for item in hypotheses if all(item['fit_checks'].values()) and not item['uncovered_needs']][:2],
            'quality_checks': checks, 'test_outcome': 'passed' if all(checks.values()) else 'needs_review',
            'unresolved_information': ['Original skill source/license and approval remain unresolved.', 'Fictional assumptions are not customer evidence.', 'Existing customer evidence is missing.' if not data.get('existing_customer_evidence') else 'Supplied customer evidence remains fictional and unverified.']}


def execution_readiness(hub, identifier):
    row = hub.by_id.get(identifier) or hub.by_slug.get(identifier)
    if row is None:
        raise ValueError('Unknown skill ID/slug; arbitrary commands and paths are not accepted.')
    approval_file = json.loads((hub.root / 'hub/execution-approvals.json').read_text())
    reviews = json.loads((hub.root / 'hub/pilot-readiness.json').read_text())
    if not isinstance(approval_file, dict) or approval_file.get('schema_version') != 1 or not isinstance(approval_file.get('approvals'), list) or not all(isinstance(entry, dict) for entry in approval_file['approvals']):
        raise ValueError('Invalid execution approval registry.')
    if not isinstance(reviews, dict) or reviews.get('schema_version') != 1 or not isinstance(reviews.get('reviews'), dict):
        raise ValueError('Invalid readiness review registry.')
    approvals = [approval for approval in approval_file['approvals'] if isinstance(approval, dict) and approval.get('skill_id') == row['id']]
    blockers = []
    path = hub.root / row['path']
    current_hash = None
    if path.is_symlink() or not path.resolve().is_relative_to(hub.root / 'skills-library') or not path.is_file():
        blockers.append('Source path is no longer a contained inactive reference file.')
    else:
        current_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        if current_hash != row['content_hash']['value']:
            blockers.append('Source bytes changed after catalog loading; re-review and approval are required.')
    if row['path'] != 'skills-library/gtm-strategy/icp-definer/SKILL.md':
        blockers.append('No registered per-skill adapter binding; Phase 4 supports only the icp-definer candidate.')
    approval = approvals[0] if len(approvals) == 1 else None
    fields = {'skill_id', 'skill_sha256', 'adapter_id', 'adapter_sha256', 'scope', 'decision', 'human_approval_evidence'}
    if approval is None:
        blockers.append('No unique explicit code-adapter allowlist entry; this legacy adapter is unapproved.')
    elif set(approval) != fields:
        blockers.append('Invalid approval fields; Phase 3 packets do not grant execution.')
    else:
        if approval['decision'] != 'approved' or not isinstance(approval['human_approval_evidence'], str) or not approval['human_approval_evidence'].strip():
            blockers.append('Explicit human approval evidence is missing.')
        if approval['skill_sha256'] != current_hash:
            blockers.append('Approval skill hash is stale.')
        if approval['adapter_id'] != ADAPTER_ID or approval['adapter_sha256'] != adapter_hash():
            blockers.append('Adapter is unregistered or its code hash has changed.')
        if approval['scope'] != 'fictional_local_only':
            blockers.append('Only fictional_local_only execution scope is implemented.')
    if row['quality_classification'] == 'external_reference_only':
        blockers.append('Reference-only resource cannot execute.')
    review = reviews.get('reviews', {}).get(row['id'], {})
    if not isinstance(review, dict):
        raise ValueError('Invalid readiness review record.')
    if review.get('skill_sha256') != current_hash:
        blockers.append('No current hash-bound readiness review.')
    required = {'status': 'ready_for_adapter_review', 'source_provenance': 'verified',
                'license_and_usage_rights': 'verified', 'dependencies': 'reviewed',
                'codex_compatibility': 'adapter_reviewed', 'security_review': 'reviewed', 'adapter_test': 'passed'}
    blockers.extend('Readiness gate unresolved: ' + key for key, value in required.items() if review.get(key) != value)
    if review.get('missing_resources') != []:
        blockers.append('Required resource status is unresolved.')
    instruction_use = getattr(hub, 'skill_use_reviews', {}).get(row['id'], {}).get('instruction_application', {'decision': 'review_required'})
    if current_hash != row['content_hash']['value']:
        instruction_use = {'decision': 'blocked', 'reason': 'Source hash changed; re-review required.'}
    return {'skill_id': row['id'], 'skill_path': row['path'], 'skill_sha256': row['content_hash']['value'],
            'review_scope': 'legacy_code_adapter_only', 'instruction_application': instruction_use,
            'status': 'blocked' if blockers else 'approved_for_local_adapter', 'blockers': blockers,
            'original_skill_approved': False, 'catalog_candidate_approved_for_adapter': not blockers,
            'original_markdown_execution_supported': False, 'scope': 'fictional_local_only',
            'approval_limit': 'Trusted reviewed repository configuration, not authenticated or tamper-proof approval. No activation or external-action authority.'}


def execute_approved(hub, identifier, data, consequential_actions=None):
    readiness = execution_readiness(hub, identifier)
    if consequential_actions:
        raise PermissionError('External or consequential actions are unsupported. Separate human approval and a separately reviewed implementation are required.')
    if readiness['status'] != 'approved_for_local_adapter':
        raise PermissionError('Execution blocked: ' + '; '.join(readiness['blockers']))
    # Fixed dispatch only: no eval/exec, imports from inputs, shell, plugins, or Markdown interpreter.
    output = independent_icp(data)
    output['mode'] = 'approved_local_adapter_demonstration'
    output['approval'] = readiness
    return output


def pilot(hub, identifier='icp-definer', data=None):
    row = hub.by_id.get(identifier) or hub.by_slug.get(identifier)
    if row is None or row['path'] != 'skills-library/gtm-strategy/icp-definer/SKILL.md':
        raise ValueError('Phase 4 pilot supports only the reviewed icp-definer candidate.')
    if data is None:
        data = json.loads((hub.root / 'examples/harborops-icp-pilot.json').read_text())
    result = independent_icp(data)
    result['original_skill_review'] = execution_readiness(hub, identifier)
    result['next_approval_step'] = 'This legacy code adapter stays blocked. For separately reviewed direct Markdown application by Codex, use skill-use and the instruction-use policy. Any adapter code, installation or external action still requires its own authorization.'
    return result


def render(result):
    from .engine import clean
    lines = ['# HarborOps fictional ICP pilot', '', result['notice'], '',
             'Mode: ' + result['mode'], 'Original skill executed: false. Imported skills activated: false. External actions: false.', '']
    if 'original_skill_review' in result:
        review = result['original_skill_review']
        lines += ['Legacy code-adapter readiness: **' + review['status'] + '**', 'This Python command does not interpret Markdown. Direct application by Codex has a separate skill-use review.', 'Source SHA-256: `' + review['skill_sha256'] + '`', '']
        lines += ['- ' + clean(item) for item in review['blockers']]
        lines.append('')
    if result['status'] == 'needs_input':
        return '\n'.join(lines + ['Missing required inputs: ' + ', '.join(result['missing_inputs']), result['next_step']]) + '\n'
    lines += ['Company: ' + clean(result['company']), 'Inputs are invented; budget is a fictional monthly software-budget assumption, not a price quote.',
              'Inputs used: ' + clean(json.dumps(result['inputs_used'])), '', '## Generated hypotheses', '']
    for item in result['hypotheses']:
        lines += ['### ' + clean(item['label']), '', 'Firmographic filters: ' + clean(json.dumps(item['firmographic_filters'])),
                  'Buyer personas: ' + clean('; '.join(role['title'] + ' — ' + role['kpi'] for role in item['buyer_personas'])),
                  'Pains: ' + clean('; '.join(item['pain_points'])), 'Signals: ' + clean('; '.join(item['buying_signals'])),
                  'Budget assumption: ' + clean(json.dumps(item['monthly_budget_assumption_usd'])),
                  'Coverage points: ' + str(item['coverage_points']) + ' — ' + item['scoring_note'],
                  'Eligibility: ' + item['eligibility'], 'Exclusions: ' + clean('; '.join(item['exclusions'])),
                  'Value proposition: ' + clean(item['value_proposition_hypothesis']),
                  'Assumptions: ' + clean('; '.join(item['assumptions_requiring_validation'])), '']
    lines += ['Shortlist for further fictional study: ' + ', '.join(result['shortlist_ids']), '',
              'Quality checks: ' + clean(json.dumps(result['quality_checks'])), 'Demonstration test outcome: ' + result['test_outcome'], '',
              'Still unresolved: ' + clean('; '.join(result['unresolved_information'])), result.get('next_approval_step', '')]
    return '\n'.join(lines) + '\n'
