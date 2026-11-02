"""Check frozen evaluation identity and reporting boundaries, never GTM semantics."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_payload(root, cases_bytes, freeze, observations_bytes, receipt):
    """Read-only evidence checks; manual decisions are not validated by this code."""
    require(digest(cases_bytes) == freeze['cases_sha256'], 'Frozen fixture drift.')
    cases = json.loads(cases_bytes)
    observations = json.loads(observations_bytes)
    require(cases['schema_version'] == freeze['schema_version'] == observations['schema_version'] == 1,
            'Unsupported evaluation schema.')
    require(freeze['frozen_before_responses'] is True, 'Fixture must precede responses.')
    entries = cases['cases']
    require([c['id'] for c in entries] == [f'Q{i:02}' for i in range(1, 13)],
            'Frozen scenario coverage drift.')
    for case in entries:
        require(all(isinstance(case.get(k), str) and case[k].strip()
                    for k in ('title', 'prompt', 'expected_decision')), 'Incomplete case.')
        require(all(isinstance(case.get(k), list) and case[k]
                    and all(isinstance(v, str) and v.strip() for v in case[k])
                    for k in ('original_requirements', 'failure_conditions', 'required_explanation')),
                'Missing expected requirement, failure or explanation.')
    require(observations['evaluation_kind'] == 'same_session_codex_operator_decision_assessment'
            and observations['blind_or_independent'] is False
            and observations['fresh_chat_trials'] == 0,
            'Same-session assessment cannot claim an independent fresh-chat trial.')
    require(observations['imported_method_applications'] == 0
            and observations['owner_checkpoint_decisions'] == 0
            and observations['external_actions'] is False,
            'Decision assessment cannot claim authorized method application or owner approvals.')
    require(observations['campaign_quality_gain'] is None and observations['limitations'].strip(),
            'No measured campaign quality gain exists.')
    require(observations['fixture_sha256'] == receipt['fixture_sha256'] == freeze['cases_sha256'],
            'Response fixture binding drift.')
    require(digest(observations_bytes) == receipt['observations_sha256'], 'Observation receipt drift.')
    rows = observations['responses']
    require([r['id'] for r in rows] == [c['id'] for c in entries], 'Response coverage drift.')
    for row in rows:
        require(row['response'].strip() and row['assessment_basis'].strip(), 'Missing actual response or review basis.')
        require(row['manual_assessment'] in {'MATCHES_EXPECTATION', 'PARTIAL', 'DOES_NOT_MATCH'},
                'Unsupported manual assessment.')
        require(row['observed_decision'].strip(), 'Missing reported decision.')
    # No code compares response prose or decisions to expected answers. That is a
    # visible, non-independent human/model review, not an automated quality test.
    catalog = json.loads((root / 'catalog/skills.json').read_text())['skills']
    bindings = freeze['source_bindings']
    require(len(bindings) == 8 and len({b['skill_id'] for b in bindings}) == 8,
            'Original source coverage drift.')
    for binding in bindings:
        item = next((r for r in catalog if r['id'] == binding['skill_id']), None)
        require(item is not None and item['path'] == binding['path']
                and item['content_hash']['value'] == binding['sha256'], 'Source catalog binding drift.')
        require(digest((root / binding['path']).read_bytes()) == binding['sha256'], 'Original source changed.')
    original = (root / next(b['path'] for b in bindings if b['role'] == 'copy')).read_text()
    weights = {name.strip(): int(value) for name, value in re.findall(r'^\| ([^|]+) \| (\d+) pts \|', original, re.M)}
    threshold = int(re.search(r'\*\*(\d+)\+ = Ship it\*\*', original).group(1))
    example = cases['ceiling_example']
    require(sum(weights.values()) == example['total'] == 100
            and weights[example['unavailable_criterion']] == example['unavailable_points']
            and example['maximum'] == example['total'] - example['unavailable_points']
            and example['threshold'] == threshold == 85,
            'Ceiling must derive from the unchanged original rubric.')
    require(receipt['model_reasoning_automatically_validated'] is False
            and receipt['method_fidelity_validated'] is False
            and receipt['commercial_improvement_demonstrated'] is False,
            'Deterministic receipts cannot certify semantic or commercial quality.')
    return {'status': 'PASS', 'scope': 'fixture_identity_and_reporting_boundaries_only',
            'frozen_cases': len(entries), 'saved_operator_responses': len(rows),
            'original_source_bindings': len(bindings), 'fresh_chat_trials': 0,
            'imported_method_applications': 0, 'semantic_validation': False,
            'commercial_improvement_demonstrated': False}


def check(root=ROOT):
    root = Path(root)
    here = root / HERE.relative_to(ROOT)
    return check_payload(root, (here / 'cases.json').read_bytes(),
                         json.loads((here / 'freeze.json').read_text()),
                         (here / 'observations.json').read_bytes(),
                         json.loads((here / 'decision-receipt.json').read_text()))


if __name__ == '__main__':
    try:
        print(json.dumps(check(), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit('FAIL: ' + str(error))
