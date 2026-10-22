"""Read-only review metadata for Codex's direct use of existing Markdown.

This module does not interpret skills, generate GTM output, or dispatch tools.
Repository review decisions are policy records, not an execution sandbox.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

REVIEW_PATH = 'hub/skill-use-reviews.json'
CLASSES = {'local_complete', 'missing_resources', 'installation_pointer',
           'external_access_required', 'local_tools_required'}
CAPABILITIES = ('instruction_application', 'local_tools', 'external_actions')


def load_reviews(root, rows):
    root = Path(root).resolve()
    data = json.loads((root / REVIEW_PATH).read_text())
    if data.get('schema_version') != 1 or not isinstance(data.get('reviews'), list):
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
