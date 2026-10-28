"""Validate the actual Phase 8 preauthorization milestone; never grants permission."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hub.multi_skill import digest, local_file
from hub.skill_use import document_hash
from hub.workbench import Workbench

HERE = Path(__file__).resolve().parent
SLUGS = ['icp-definer', 'persona-definer', 'offer-definer',
         'campaign-angle-finder', 'campaign-copywriting', 'spam-word-checker']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def check_boundary(state, packet, project):
    require(state['project_id'] == packet['run_id'] == project, 'Project identity drift.')
    require(state['status'] == 'AWAITING_AUTHORIZATION', 'Unexpected pilot milestone.')
    require(state['authorization_id'] is None, 'Pilot must not select a grant.')
    require(state['started'] == {} and state['records'] == {} and state['final'] is None,
            'Original methods must not have started or produced results.')
    require(not state.get('checkpoints'), 'No method confirmations may be fabricated.')
    require(packet['kind'] == 'approval_request_not_authority' and packet['scope'] == 'fictional_text_only',
            'An approval request is not authority.')
    require(packet['objective'] == state['objective'] and packet['brief'] == state['brief'], 'Intake drift.')
    require(packet['design'] == {'queries': state['queries'], 'steps': state['steps']}, 'Design drift.')
    for field in ('objective', 'brief', 'design'):
        require(packet[field + '_sha256'] == document_hash(packet[field]), 'Packet binding drift: ' + field)
    require([s['skill'] for s in packet['design']['steps']] == SLUGS, 'Skill scope drift.')


def check(root=ROOT):
    root = Path(root)
    here = root / HERE.relative_to(ROOT)
    baseline = read(here / 'baseline.json')
    for path, expected in baseline['protected_sha256'].items():
        require(digest(local_file(root, path)) == expected, 'Protected main file changed: ' + path)
    tracked = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', baseline['base_commit']], cwd=root, text=True).splitlines()
    require(set(baseline['protected_sha256']) == set(tracked) - {'AGENTS.md', 'README.md', 'docs/workbench-first-run.md'},
            'Preservation inventory coverage drift.')
    for path in ('AGENTS.md', 'README.md', 'docs/workbench-first-run.md'):
        require('codex-workbench-operator.md' in (root / path).read_text(), 'Operator guide entrypoint missing: ' + path)
    require(digest(here / 'cases.json') == baseline['case_fixture_sha256'], 'Frozen cases changed.')
    cases = read(here / 'cases.json')['cases']
    results = read(here / 'deterministic-results.json')
    require(results['case_fixture_sha256'] == baseline['case_fixture_sha256'] and results['status'] == 'PASS', 'Probe fixture/result drift.')
    require([c['id'] for c in cases] == [r['id'] for r in results['results']] and len(cases) == 9, 'Scenario coverage drift.')
    require(all(r['result'] == 'PASS' and r['model_reasoning_tested'] is False for r in results['results']),
            'Deterministic probes cannot claim model trials.')
    project = read(here / 'pilot/project.json')['project_id']
    w = Workbench(root)
    state = w.load(project)
    packet = read(here / 'pilot/approval-request.json')
    check_boundary(state, packet, project)
    require(read(local_file(w.folder(project), state['approval_ref'])) == packet, 'Actual saved packet differs.')
    require(read(here / 'pilot/workflow-draft.json') == packet['design'], 'Draft differs from approved scope request.')
    require(w.validate(project)['status'] == 'PASS', 'Actual Workbench validation failed.')
    inventory = read(here / 'pilot/project-inventory.json')
    actual = {str(p.relative_to(w.folder(project))): digest(p) for p in w.folder(project).rglob('*') if p.is_file()}
    require(actual == inventory['files'], 'Canonical project inventory drift.')
    require(inventory['count'] == len(actual), 'Canonical project count drift.')
    registry = read(root / 'hub/workflow-authorizations.json')
    require(not any(g['run_id'] == project for g in registry['grants']), 'Pilot has a grant before owner approval.')
    reviews = read(here / 'pilot/source-reviews-pending.json')
    require([r['skill_id'] for r in reviews] == [s['skill_id'] for s in packet['skills']], 'Review scope mismatch.')
    for review, spec in zip(reviews, packet['skills']):
        source = local_file(root, review['path'])
        require(review['path'] == spec['path'] and review['source_sha256'] == spec['source_sha256'] == digest(source), 'Source hash drift.')
        require(review['complete_source_read'] is True and review['lines_read'] == len(source.read_text().splitlines()), 'Incomplete source review metadata.')
        require(review['decision']['decision'] == 'review_required', 'Pending review cannot approve application.')
    receipts = [json.loads(line) for line in (here / 'pilot/commands.jsonl').read_text().splitlines()]
    require(len(receipts) == 9, 'Pilot command count drift.')
    require([r['argv'][4] for r in receipts[:7]] == ['start', 'overview', 'prepare', 'evidence', 'evidence', 'evidence', 'approval-request']
            and sorted(r['argv'][4] for r in receipts[7:]) == ['resume', 'validate'],
            'Unexpected pilot operation or inferred application.')
    for receipt in receipts:
        require(receipt['returncode'] == 0, 'Pilot command failed.')
        for stream in ('stdout', 'stderr'):
            require(digest(local_file(here, receipt[stream])) == receipt[stream + '_sha256'], 'CLI receipt drift.')
    resumed = read(here / next(r['stdout'] for r in receipts if r['argv'][4] == 'resume'))
    require(resumed['revision'] == state['revision'] == 6 and resumed['completed_steps'] == 0,
            'Resume did not preserve the actual milestone.')
    require(resumed['artifacts']['approval_request'] == state['approval_ref'], 'Resume lost the exact next decision.')
    require('48 hours' in (here / 'pilot/authorization-request.md').read_text(), 'Finite duration proposal missing.')
    require(digest(here / 'pilot/approval-request.json') in (here / 'pilot/authorization-request.md').read_text(), 'Readable approval packet identity missing.')
    return {'status': 'PASS', 'milestone': 'PREAUTHORIZATION_ONLY', 'pilot_status': 'AWAITING_AUTHORIZATION',
            'protected_main_files': len(baseline['protected_sha256']), 'unchanged_imported_skills': 158,
            'frozen_scenarios': 9, 'deterministic_probes': 9, 'actual_codex_pilots': 1,
            'independent_fresh_chat_trials': 0, 'internal_workbench_cli_calls': 9,
            'started_methods': 0, 'actual_applications': 0, 'actual_owner_approvals': 0,
            'method_fidelity': 'NOT_EVALUATED', 'deliverable_quality': 'NOT_EVALUATED',
            'commercial_effectiveness': 'UNVERIFIED'}


if __name__ == '__main__':
    try:
        print(json.dumps(check(), indent=2))
    except (ValueError, KeyError, OSError, TypeError) as error:
        print('Phase 8 evidence error: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
