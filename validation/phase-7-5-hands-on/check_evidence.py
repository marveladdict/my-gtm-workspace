#!/usr/bin/env python3
"""Recheck actual Phase 7.5 evidence with original standard-library code."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from hub.workbench import Workbench


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check():
    project = read(HERE / 'project.json')['project_id']
    w = Workbench(ROOT)
    folder = w.folder(project)
    state = w.load(project)
    result = w.validate(project)
    assert state['status'] == 'PARTIAL' and result['status'] == 'PASS'
    workflow = result['workflow']
    assert workflow['status'] == 'PASS'
    assert workflow['applications'] == 7 and workflow['handoffs'] == 14
    assert workflow['final_contributions'] == 7
    assert workflow['application_statuses']['experiment'] == 'PARTIAL'

    baseline = read(HERE / 'baseline.json')
    protected = baseline['protected_sha256']
    unchanged = [p for p, digest in protected.items()
                 if p != 'hub/workflow-authorizations.json' and sha(ROOT / p) == digest]
    assert len(unchanged) == len(protected) - 1
    registry = read(ROOT / 'hub/workflow-authorizations.json')
    old = json.loads(subprocess.check_output(
        ['git', 'show', baseline['base_commit'] + ':hub/workflow-authorizations.json'],
        cwd=ROOT, text=True))
    auth = 'phase75-signalharbor-text'
    assert [g for g in registry['grants'] if g['authorization_id'] != auth] == old['grants']
    grant = next(g for g in registry['grants'] if g['authorization_id'] == auth)
    assert grant['state'] == 'archived'
    assert grant['capabilities'] == ['historical_validation']
    assert grant['plan_sha256'] == sha(folder / 'run/plan.json')
    assert grant['manifest_sha256'] == sha(folder / 'run/run.json')
    assert read(HERE / 'owner-approval.json')['approval_request_sha256'] == sha(HERE / 'approval-request.json')
    active = read(HERE / 'grant-at-application.json')
    assert active['state'] == 'active' and active['run_id'] == project
    assert all(active[k] == grant[k] for k in active
               if k not in {'state', 'capabilities'})

    record = state['records']['copy']
    artifacts = {Path(a['path']).name: folder / a['path']
                 for a in record['additional_artifacts']}
    drafts = read(artifacts['drafts.json'])
    for n in (1, 2, 3):
        response = read(artifacts[f'checkpoint-{n}-response.json'])
        assert response['status'] == 'approved'
        assert response['request_sha256'] == sha(artifacts[f'checkpoint-{n}-request.md'])
    decision = read(artifacts['checkpoint-2-response.json'])
    body_decision = read(artifacts['checkpoint-3-response.json'])
    assert body_decision['selected_option'] == 1
    bodies = [json.loads(line.strip()[6:])
              for line in artifacts['variants.yaml'].read_text().splitlines()
              if line.strip().startswith('body: ')]
    assert bodies == [d['body'] for d in drafts]
    copy_text = (folder / record['output']['path']).read_text()
    copy_blocks = re.findall(r'```text\n(.*?)\n```', copy_text, re.S)
    assert len(copy_blocks) == 9 and copy_blocks[:6] == bodies
    for draft in drafts:
        assert 50 <= len(draft['body'].split()) <= 90
        assert draft['body'].endswith(body_decision['cta'])
        assert '—' not in draft['body']
        if draft['step'] == 1:
            assert draft['subject'] == decision['subject']
            assert draft['body'].startswith(decision['first_line'])
    qa_text = (folder / state['records']['qa']['output']['path']).read_text()
    assert re.findall(r'```text\n(.*?)\n```', qa_text, re.S) == copy_blocks

    angles = state['records']['angles']
    angle_text = (folder / angles['output']['path']).read_text()
    hooks = re.findall(r'\*\*Campaign hook:\*\* “([^”]+)”', angle_text)
    subjects = re.findall(r'\*\*Two-word subject:\*\* `([^`]+)`', angle_text)
    assert len(hooks) == len(subjects) == 3
    assert all(10 <= len(h.split()) <= 20 for h in hooks)
    assert all(len(s.split()) == 2 and s == s.lower() for s in subjects)
    correction = next(folder / a['path'] for a in angles['additional_artifacts']
                      if Path(a['path']).name == 'offer-format-correction.md')
    corrected = "Which recurring support theme deserves the next product review? Let's assess it."
    assert len(corrected) == 80 and corrected in correction.read_text()

    exp = state['records']['experiment']
    assert exp['status'] == 'PARTIAL' and exp['incomplete_requirements']
    exp_yaml = next(folder / a['path'] for a in exp['additional_artifacts']
                    if Path(a['path']).name == 'experiment.yaml').read_text()
    for field in ('baseline', 'minimum_sends_per_arm', 'measurement_date', 'winner', 'confidence', 'decision'):
        assert field + ': null' in exp_yaml

    export = folder / state['export_directory']
    strategy = (export / 'strategy.md').read_text()
    assert all(body in strategy for body in copy_blocks[-3:])
    assert '81/100' in strategy and '85+' in strategy and 'PARTIAL' in strategy
    assert sha(HERE / 'signalharbor-gtm-strategy.md') == sha(export / 'strategy.md')
    deliverables = read(HERE / 'deliverables.json')
    assert deliverables['strategy_sha256'] == sha(export / 'strategy.md')
    archive = HERE / deliverables['project_archive']
    assert deliverables['archive_sha256'] == sha(archive)
    actual_files = {str(p.relative_to(folder.parent)): p for p in folder.rglob('*') if p.is_file()}
    with zipfile.ZipFile(archive) as z:
        assert set(z.namelist()) == set(actual_files)
        assert len(actual_files) == deliverables['archive_files']
        for name, path in actual_files.items():
            assert z.read(name) == path.read_bytes()

    receipt = read(HERE / 'command-receipts.json')
    compressed = HERE / receipt['captures']
    raw = gzip.decompress(compressed.read_bytes())
    assert sha(compressed) == receipt['compressed_sha256']
    assert hashlib.sha256(raw).hexdigest() == receipt['uncompressed_sha256']
    calls = [json.loads(line) for line in raw.splitlines()]
    assert len(calls) == receipt['invocations'] == 59
    assert sum(c['exit_code'] != 0 for c in calls) == receipt['expected_rejections'] == 6
    assert all(c['exit_code'] == c['expected_exit_code'] for c in calls)
    for name in ('everyday-checks-before-archive.json', 'everyday-checks-after-archive.json'):
        assert all(c['status'] == 'PASS' for c in read(HERE / name))
    suite = read(HERE / 'checks/final/results.json')
    assert len(suite) == 8 and all(r['exit_code'] == 0 for r in suite)
    assert 'Ran 211 tests' in (HERE / 'checks/final/unittest.stderr').read_text()
    history = read(HERE / 'checks/final/history.stdout')
    assert history['status'] == 'PARTIAL'
    assert history['historical_reproducibility']['status'] == 'PASS'
    return {'status': 'PASS', 'project_id': project, 'project_status': state['status'],
            'applications': 7, 'intermediate_handoffs': 14, 'final_contributions': 7,
            'owner_decisions': 4, 'workbench_cli_invocations': len(calls),
            'expected_cli_rejections': 6, 'protected_files_unchanged': len(unchanged),
            'all_preexisting_grants_preserved': True, 'new_grant': 'archived',
            'archive_files_byte_verified': len(actual_files), 'copy_source_score': 81,
            'experiment_status': 'PARTIAL', 'historical_audit_status': 'PARTIAL',
            'notice': 'Validates evidence bindings and selected text properties, not independent reasoning, market truth, campaign effectiveness, rights or shipping readiness.'}


if __name__ == '__main__':
    try:
        print(json.dumps(check(), indent=2))
    except (AssertionError, ValueError, KeyError, OSError) as error:
        print('Phase 7.5 evidence check failed: ' + repr(error), file=sys.stderr)
        raise SystemExit(1)
