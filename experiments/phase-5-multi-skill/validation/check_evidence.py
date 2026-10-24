#!/usr/bin/env python3
"""Read-only check of the saved Phase 5 run, not a GTM answer generator."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from hub.engine import Hub
from hub.multi_skill import check_preservation, check_run


def retrieval_only(plan):
    """Old logs retain their historical approvals, never current authority."""
    from hub.multi_skill import retrieval_snapshot
    result = retrieval_snapshot(plan)
    for step in result['steps']:
        step['review'].pop('instruction_application', None)
    return result


def validate():
    base = Path(__file__).resolve().parents[1]
    hub = Hub()
    runs = {f'scenario-{n}': check_run(hub, base / f'scenario-{n}') for n in (1, 2)}
    preservation = check_preservation(hub, json.loads((base / 'validation/baseline.json').read_text()))
    # Check concrete properties that are mechanically decidable. These assertions
    # do not decide whether the chosen tensions are commercially appropriate.
    angles = (base / 'scenario-1/applications/angles/output.md').read_text()
    hooks = re.findall(r'^Campaign hook: (.+)$', angles, re.M)
    subjects = re.findall(r'^Subject line: (.+)$', angles, re.M)
    if len(hooks) != 3 or len(subjects) != 3:
        raise ValueError('Exactly three angle hooks and subjects required.')
    for hook, subject in zip(hooks, subjects):
        if not 10 <= len(hook.split()) <= 20 or hook.endswith('?') or hook.startswith(('Why ', 'How ', 'What ')):
            raise ValueError('Angle hook format violates the reviewed method.')
        if len(subject.split()) != 2 or subject != subject.lower():
            raise ValueError('Angle subject format violates the reviewed method.')
    for n in (1, 2):
        text = (base / f'scenario-{n}/applications/icp/output.md').read_text()
        rows = re.findall(r'^\| H[1-4] .+?\| ([1-5]) \| ([1-5]) \| ([1-5]) \| ([1-5]) \| (\d+) \|$', text, re.M)
        if len(rows) != 4 or any(sum(map(int, row[:4])) != int(row[4]) for row in rows):
            raise ValueError('ICP hypothesis scoring arithmetic drift.')
    yaml_text = (base / 'scenario-1/applications/experiment/experiment.yaml').read_text()
    # Targeted null-result guard for this known fixture; not a general YAML parser.
    for key in ('smartlead_campaign_id', 'control_positive_reply_rate', 'variant_positive_reply_rate', 'winner', 'confidence', 'decision'):
        values = re.findall(r'^\s*' + key + r': (.+)$', yaml_text, re.M)
        if not values or any(v != 'null' for v in values):
            raise ValueError('Experiment contains invented campaign IDs/results.')
    for case, expected in (('third-request', 'review_required'), ('missing-information', 'needs_information'), ('unavailable-service', 'blocked')):
        p = base / 'validation/robustness' / case
        saved = json.loads((p / 'stdout.json').read_text())
        from hub.multi_skill import prepare
        actual = prepare(hub, saved['objective'], json.loads((p / 'brief.json').read_text()), json.loads((p / 'design.json').read_text()))
        if retrieval_only(actual) != retrieval_only(saved) or actual['status'] != expected:
            raise ValueError('Robustness result drift: ' + case)
    permission_base = base / 'validation/permission-fix/starting-integrity.json'
    if permission_base.exists():
        from hub.multi_skill import digest
        checkpoint = json.loads(permission_base.read_text())
        if any(digest(ROOT / path) != sha for path, sha in checkpoint['preserved_files'].items()):
            raise ValueError('Original Phase 5 evidence or protected sources changed during permission correction.')
        if digest(ROOT / 'hub/skill-use-reviews.json') != checkpoint['global_review_baseline_sha256']:
            raise ValueError('Global approval overlay differs from the pre-Phase-5 baseline.')
    return {'status': 'PASS', 'runs': runs, 'preservation': preservation,
            'content_checks': ['three constrained angle hooks/subjects', 'eight ICP score totals', 'null experiment IDs/results', 'three replayed robustness plans'],
            'limits': 'Structure, hashes and exact excerpts only. Same-model semantic evaluation is separate; no live effectiveness or authenticated operation audit.'}


if __name__ == '__main__':
    try:
        print(json.dumps(validate(), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as error:
        print('Evidence check failed: ' + str(error), file=sys.stderr)
        sys.exit(1)
