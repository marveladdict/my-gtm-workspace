"""Read-only review metadata for Codex's direct use of existing Markdown.

This module does not interpret skills, generate GTM output, or dispatch tools.
Repository review decisions are policy records, not an execution sandbox.
"""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

REVIEW_PATH = 'hub/skill-use-reviews.json'
CLASSES = {'local_complete', 'missing_resources', 'installation_pointer',
           'external_access_required', 'local_tools_required'}
CAPABILITIES = ('instruction_application', 'local_tools', 'external_actions')
RUN_AUTHORIZATION_PATH = 'hub/workflow-authorizations.json'


def document_hash(value):
    """Bind JSON meaning, independent of whitespace/key ordering."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def _policy_file(root, relative):
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise PermissionError('Authorization evidence must use a relative repository path.')
    root = Path(root).resolve()
    path = root / relative
    if (not path.resolve().is_relative_to(root) or not path.is_file()
            or any(p.is_symlink() for p in [path, *path.parents])):
        raise PermissionError('Unsafe or missing authorization evidence.')
    return path


def require_run_capability(root, identifier, authorization_id, *, run_id, run_dir,
                           objective, brief, design, purpose='instruction_application',
                           plan_sha256=None, manifest_sha256=None):
    """Check repository-reviewed grants; caller/saved review assertions grant nothing.

    The registry is trusted policy, reviewed like code, not a signed identity
    service. Changing it requires a new applicable owner-authorized review.
    Archived grants can validate evidence only, never authorize another use.
    """
    if purpose not in {'instruction_application', 'historical_validation'}:
        raise PermissionError('Run authorization cannot grant tools or external actions.')
    if (not isinstance(authorization_id, str) or not authorization_id or not isinstance(run_id, str)
            or not run_id or not isinstance(brief, dict) or not isinstance(design, dict)
            or not isinstance(objective, str) or not objective or not isinstance(run_dir, (str, Path))):
        raise PermissionError('An explicit registered authorization and run ID are required.')
    root = Path(root).resolve()
    registry = json.loads(_policy_file(root, RUN_AUTHORIZATION_PATH).read_text())
    if not isinstance(registry, dict):
        raise PermissionError('Invalid run authorization registry.')
    grants = registry.get('grants')
    if registry.get('schema_version') != 1 or not isinstance(grants, list):
        raise PermissionError('Invalid run authorization registry.')
    ids = [g.get('authorization_id') for g in grants if isinstance(g, dict)]
    if len(ids) != len(grants) or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise PermissionError('Invalid or duplicate registered authorizations.')
    grant = next((g for g in grants if g['authorization_id'] == authorization_id), None)
    if grant is None:
        raise PermissionError('Unknown run authorization; saved approvals are not authority.')
    state = grant.get('state')
    capabilities = grant.get('capabilities')
    if (state not in {'active', 'archived'} or not isinstance(capabilities, list)
            or not capabilities or not all(isinstance(c, str) for c in capabilities)
            or len(set(capabilities)) != len(capabilities)
            or not set(capabilities) <= {'instruction_application', 'historical_validation'}
            or purpose not in capabilities or grant.get('scope') != 'fictional_text_only'
            or brief.get('fictional') is not True):
        raise PermissionError('Run authorization is revoked, invalid or out of scope.')
    if state == 'archived' and (purpose != 'historical_validation' or capabilities != ['historical_validation']):
        raise PermissionError('Archived approval permits historical validation only.')
    if state == 'active':
        try:
            expiry_text = grant.get('expires_at')
            if not isinstance(expiry_text, str):
                raise ValueError('missing expiry')
            expiry = datetime.fromisoformat(expiry_text.replace('Z', '+00:00'))
            if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
                raise ValueError('expired')
        except (KeyError, TypeError, ValueError):
            raise PermissionError('Active run authorization is stale or lacks a valid expiry.') from None
        relative_dir = grant.get('run_directory')
        if not isinstance(relative_dir, str) or not relative_dir or Path(relative_dir).is_absolute():
            raise PermissionError('Run authorization directory mismatch.')
        expected_dir = root / relative_dir
        if (not expected_dir.resolve().is_relative_to(root) or Path(run_dir).resolve() != expected_dir.resolve()
                or expected_dir == root or any(p.is_symlink() for p in [expected_dir, *expected_dir.parents])):
            raise PermissionError('Run authorization directory mismatch.')
    expected = {'run_id': run_id, 'objective_sha256': document_hash(objective),
                'brief_sha256': document_hash(brief), 'design_sha256': document_hash(design)}
    if any(grant.get(key) != value for key, value in expected.items()):
        raise PermissionError('Run authorization identity or input binding mismatch.')
    if state == 'archived' and (grant.get('plan_sha256') != plan_sha256
                               or grant.get('manifest_sha256') != manifest_sha256):
        raise PermissionError('Historical authorization snapshot drift or manifest mismatch.')
    evidence = grant.get('review_evidence', {})
    if not isinstance(evidence, dict):
        raise PermissionError('Invalid run review evidence reference.')
    source = _policy_file(root, evidence.get('path'))
    if hashlib.sha256(source.read_bytes()).hexdigest() != evidence.get('sha256'):
        raise PermissionError('Stale or forged run review evidence.')
    entries = json.loads(source.read_text())
    if not isinstance(entries, list) or not all(isinstance(r, dict) for r in entries):
        raise PermissionError('Invalid run review evidence.')
    rows = json.loads((root / 'catalog/skills.json').read_text())['skills']
    reviews = load_reviews(root, rows)
    current = report(reviews, identifier)['reviews'][0]
    skills = grant.get('skills', [])
    if (not isinstance(skills, list) or not all(isinstance(s, dict) and isinstance(s.get('skill_id'), str) for s in skills)
            or len({s.get('skill_id') for s in skills}) != len(skills)):
        raise PermissionError('Invalid run skill bindings.')
    binding = next((s for s in skills if s.get('skill_id') == current['skill_id']), None)
    found = [r for r in entries if r.get('skill_id') == current['skill_id']]
    if binding is None or len(found) != 1:
        raise PermissionError('Skill has no registered per-run review.')
    review = found[0]
    if (binding.get('path') != current['path'] or binding.get('source_sha256') != current['skill_sha256']
            or binding.get('review_sha256') != document_hash(review)
            or review.get('path') != current['path']
            or review.get('source_sha256') != current['skill_sha256']
            or current['classification'] != 'local_complete' or current['reasoning_scope'] != 'complete'
            or (purpose == 'instruction_application' and current['instruction_application']['decision'] == 'blocked')):
        raise PermissionError('Run skill identity/hash or current compatibility mismatch.')
    decision = review.get('decision', {})
    if not isinstance(decision, dict):
        raise PermissionError('Incomplete per-run instruction-use review.')
    expected_decision = {'decision': 'approved', 'full_text_review': True,
                         'compatibility': 'direct_markdown', 'safety': 'reviewed_text_only',
                         'scope': 'fictional_text_only', 'rights': 'no_express_private_use_restriction_identified'}
    if (review.get('complete_source_read') is not True or decision.get('full_text_review') is not True
            or any(decision.get(k) != v for k, v in expected_decision.items())
            or any(not isinstance(decision.get(k), str) or not decision[k].strip()
                   for k in ('authorization', 'reviewer', 'reviewed_on', 'review_document'))):
        raise PermissionError('Incomplete per-run instruction-use review.')
    return review


def load_reviews(root, rows):
    root = Path(root).resolve()
    data = json.loads((root / REVIEW_PATH).read_text())
    if not isinstance(data, dict) or data.get('schema_version') != 1 or not isinstance(data.get('reviews'), list):
        raise ValueError('Invalid skill-use review schema.')
    by_id = {row['id']: row for row in rows}
    reviews = {}
    for review in data['reviews']:
        if not isinstance(review, dict):
            raise ValueError('Skill-use review must be an object.')
        key = review.get('skill_id')
        if key not in by_id or key in reviews:
            raise ValueError('Unknown or duplicate skill-use review ID.')
        row = by_id[key]
        path = root / row['path']
        if (path.is_symlink() or not path.is_file()
                or not path.resolve().is_relative_to(root / 'skills-library')
                or review.get('path') != row['path']
                or review.get('skill_sha256') != row['content_hash']['value']
                or hashlib.sha256(path.read_bytes()).hexdigest() != review['skill_sha256']):
            raise ValueError('Stale or unsafe skill-use source: ' + key)
        if review.get('classification') not in CLASSES or review.get('reasoning_scope') not in {'complete', 'partial', 'none'}:
            raise ValueError('Invalid skill-use classification: ' + key)
        if (not isinstance(review.get('required_resources'), list)
                or any(not isinstance(v, str) or not v.strip() for v in review['required_resources'])
                or type(review.get('optional_external')) is not bool
                or not isinstance(review.get('notes'), str) or not review['notes'].strip()):
            raise ValueError('Missing skill-use resource assessment: ' + key)
        lines = review.get('evidence_lines')
        if not isinstance(lines, list) or not lines or any(type(n) is not int or not 1 <= n <= len(path.read_text().splitlines()) for n in lines):
            raise ValueError('Invalid skill-use evidence lines: ' + key)
        decision = review.get('instruction_application', {})
        if not isinstance(decision, dict) or decision.get('decision') not in {'approved', 'review_required', 'blocked'}:
            raise ValueError('Missing instruction-use decision: ' + key)
        if decision['decision'] == 'approved':
            expected = {'full_text_review': True, 'compatibility': 'direct_markdown',
                        'safety': 'reviewed_text_only', 'scope': 'fictional_text_only',
                        'rights': 'no_express_private_use_restriction_identified'}
            if (review['classification'] != 'local_complete' or review['reasoning_scope'] != 'complete'
                    or any(decision.get(k) != v for k, v in expected.items())
                    or any(not isinstance(decision.get(k), str) or not decision[k].strip()
                           for k in ('authorization', 'reviewer', 'reviewed_on', 'review_document'))):
                raise ValueError('Incomplete or incompatible instruction-use approval: ' + key)
        reviews[key] = review
    if reviews.keys() != by_id.keys():
        raise ValueError('Skill-use reviews must cover the entire catalog.')
    return reviews


def capability_status(review):
    return {'instruction_application': review['instruction_application']['decision'],
            'local_tools': 'requires_explicit_authorization',
            'external_actions': 'requires_explicit_authorization'}


def require_capability(root, identifier, capability, fictional=False):
    """Recheck current repository evidence for one scope; never perform it."""
    if capability not in CAPABILITIES:
        raise ValueError('Unknown skill capability.')
    if capability != 'instruction_application':
        raise PermissionError('Skill instructions do not authorize tools or external actions.')
    root = Path(root).resolve()
    rows = json.loads((root / 'catalog/skills.json').read_text())['skills']
    reviews = load_reviews(root, rows)
    review = report(reviews, identifier)['reviews'][0]
    if fictional is not True or capability_status(review)[capability] != 'approved':
        raise PermissionError('A current reviewed fictional-text instruction scope is required.')


def report(reviews, identifier=None):
    selected = list(reviews.values())
    if identifier is not None:
        selected = [r for r in selected if r['skill_id'] == identifier or Path(r['path']).parent.name == identifier]
        if len(selected) != 1:
            raise ValueError('Unknown or ambiguous skill ID/slug.')
    return {'kind': 'skill_use', 'count': len(selected),
            'classification_counts': dict(sorted(Counter(r['classification'] for r in selected).items())),
            'reviews': [{**r, 'capabilities': capability_status(r)} for r in selected],
            'notice': 'Review status only. Codex must read the original path and apply its instructions in the conversation. No model, code, or external action was invoked.',
            'rights_notice': 'Provenance/license may remain unknown. Private instruction-use decisions do not establish a license or grant redistribution permission.'}
