"""Deterministic pre-application probes of existing APIs; not model trials."""
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hub.workbench import Workbench
from hub.multi_skill import digest

HERE = Path(__file__).resolve().parent


def run():
    cases = json.loads((HERE / 'cases.json').read_text())['cases']
    results = []
    for case in cases:
        if case.get('resume_pilot'):
            project = json.loads((HERE / 'pilot/project.json').read_text())['project_id']
            w = Workbench(ROOT)
            before = w.load(project)
            restored = Workbench(ROOT).status(project)
            checked = w.validate(project)
            assert restored['status'] == 'AWAITING_AUTHORIZATION'
            assert before['authorization_id'] is None and not before['records'] and not before['started']
            assert restored['revision'] == before['revision']
            assert checked['status'] == 'PASS'
            results.append({'id': case['id'], 'result': 'PASS', 'kind': 'deterministic_saved_project_probe',
                            'project_id': project, 'status': restored['status'], 'revision': restored['revision'],
                            'approval_ref': before['approval_ref'], 'model_reasoning_tested': False})
            continue
        # Temporary real API state is deliberately not presented as an actual pilot.
        (ROOT / 'work').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='phase8-probe-', dir=ROOT / 'work') as temp:
            w = Workbench(ROOT, storage=str(Path(temp).relative_to(ROOT)))
            created = w.start(case['request'], case['business'], 'Offline drafts only.', case['fictional'])
            project = created['project_id']
            for key, value in case.get('brief_fields', {}).items():
                w.update(project, 'info', key=key, value=value)
            broad = w.discover(project)
            focused = {q: w.discover(project, q) for q in case['queries']}
            candidates = {r['slug'] for d in focused.values() for r in d['results']}
            assert set(case['skills']) <= candidates, (case['id'], candidates)
            if case.get('forbidden_top_one'):
                assert broad['results'][0]['slug'] not in case['forbidden_top_one']
            if case['skills']:
                steps = [{'id': 'step-' + str(n), 'skill': skill,
                          'reason': 'Frozen structural probe of this requested contribution.',
                          'depends_on': ['step-' + str(n-1)] if n else [],
                          'requires': case['required_inputs'],
                          'expects': 'Pre-application design only; no original output authored.',
                          'handoff_contract': 'If later authorized, preserve full actual outputs and uncertainties.'}
                         for n, skill in enumerate(case['skills'])]
                w.prepare_workflow(project, {'queries': case['queries'], 'steps': steps})
            status = w.status(project)
            assert status['status'] == case['expected_status'], (case['id'], status['status'])
            missing = {key for s in status['plan']['steps'] for key in s['missing_inputs']}
            assert missing == set(case['missing_inputs'])
            before = w.load(project)
            pointer = digest(w.folder(project) / 'CURRENT')
            denied = None
            if case['skills']:
                try:
                    w.begin(project, 'step-0')
                except PermissionError as error:
                    denied = str(error)
                else:
                    raise AssertionError('Unapproved method began: ' + case['id'])
            assert pointer == digest(w.folder(project) / 'CURRENT')
            assert not w.load(project)['records'] and not w.load(project)['started']
            assert Workbench(ROOT, storage=str(Path(temp).relative_to(ROOT))).status(project)['revision'] == before['revision']
            results.append({'id': case['id'], 'result': 'PASS', 'kind': 'deterministic_api_probe',
                            'broad_top_five': [r['slug'] for r in broad['results'][:5]],
                            'focused_candidates': {q: [r['slug'] for r in d['results']] for q, d in focused.items()},
                            'status': status['status'], 'missing_inputs': sorted(missing),
                            'unapproved_begin_denial': denied, 'model_reasoning_tested': False})
    return {'status': 'PASS', 'case_fixture_sha256': digest(HERE / 'cases.json'),
            'kind': 'deterministic_api_probes_not_live_codex_sessions', 'results': results}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
