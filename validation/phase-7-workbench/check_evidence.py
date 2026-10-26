"""Read-only Phase 7 preservation, project and actual-handoff verification."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hub.multi_skill import check_preservation, digest, local_file, check_run
from hub.skill_use import document_hash
from hub.workbench import Workbench, load_json

BASE = ROOT / 'validation/phase-7-workbench'


def validate():
    baseline = load_json(BASE / 'baseline.json')
    workbench = Workbench(ROOT)
    preservation = check_preservation(workbench.hub, baseline)
    for name, expected in baseline['policy_sha256'].items():
        if name != 'hub/workflow-authorizations.json' and digest(ROOT / name) != expected:
            raise ValueError('Protected standing policy changed: ' + name)
    original = json.loads(subprocess.check_output(['git', 'show', baseline['starting_commit'] + ':hub/workflow-authorizations.json'], cwd=ROOT, text=True))
    policy = load_json(ROOT / 'hub/workflow-authorizations.json')
    if policy['grants'][:len(original['grants'])] != original['grants']:
        raise ValueError('Pre-Phase-7 grants changed.')
    index = json.loads((BASE / 'examples.json').read_text())
    if [x['scenario'] for x in index] != ['A', 'B', 'C'] or len({x['project_id'] for x in index}) != 3:
        raise ValueError('Three distinct actual scenarios are required.')
    audits = json.loads((BASE / 'authorization-evidence.json').read_text())
    outcomes, all_skills, record_states, complete_skills, partial_skills = {}, set(), Counter(), set(), set()
    for item in index:
        project = item['project_id']
        state = workbench.load(project)
        folder = workbench.folder(project)
        checked = workbench.validate(project)
        evidence = check_run(workbench.hub, folder / 'run', minimum=len(state['steps']))
        audit = next(a for a in audits if a['project_id'] == project)
        at_application = audit['grant_at_application']
        if audit['owner_approval'] != 'Authorize all three exact runs' or at_application['state'] != 'active':
            raise ValueError('Applicable owner authorization not recorded.')
        grant = next(g for g in policy['grants'] if g['run_id'] == project)
        if grant['state'] != 'archived' or grant['capabilities'] != ['historical_validation']:
            raise ValueError('Completed grants must be archived.')
        if any(grant[k] != at_application[k] for k in ('objective_sha256', 'brief_sha256', 'design_sha256', 'review_evidence', 'skills')):
            raise ValueError('Application/archive scope changed.')
        for step, record in state['records'].items():
            all_skills.add(record['skill_id'])
            (complete_skills if record['status'] == 'PASS' else partial_skills).add(record['skill_id'])
            record_states[record['status']] += 1
            inputs = load_json(local_file(folder, record['input']['path']))
            for producer, upstream in inputs['upstream_outputs'].items():
                source = state['records'][producer]['output']
                if upstream['reference'] != source or upstream['text'] != local_file(folder, source['path']).read_text():
                    raise ValueError('Actual upstream output differs from saved input.')
        synth = load_json(local_file(folder, state['synthesis_ref']))
        draft_input = load_json(local_file(folder, state['synthesis_started']))
        expected_outputs = {s: local_file(folder, r['output']['path']).read_text() for s, r in state['records'].items()}
        if synth['outputs'] != expected_outputs or draft_input['outputs'] != expected_outputs:
            raise ValueError('Full actual synthesis inputs differ from recorded outputs.')
        if workbench.plan(project, state)['status'] != 'blocked':
            raise ValueError('Archived authorization incorrectly permits new application.')
        outcomes[item['scenario']] = {'project_id': project, 'status': workbench.status(project)['status'],
            'saved_status': state['status'], 'revision': state['revision'], 'workflow': evidence,
            'project_validation': checked['status'], 'deliverables': str((folder / state['export_directory']).relative_to(ROOT))}
    if record_states != Counter({'PASS': 11, 'PARTIAL': 2}) or len(all_skills) != 9:
        raise ValueError('Actual application totals differ from the report.')
    if [outcomes[x]['status'] for x in 'ABC'] != ['PARTIAL', 'COMPLETED', 'PARTIAL']:
        raise ValueError('Reported project outcomes differ.')
    a_folder = workbench.folder(outcomes['A']['project_id'])
    a_state = workbench.load(outcomes['A']['project_id'])
    angles = local_file(a_folder, a_state['records']['angles']['output']['path']).read_text()
    hooks = re.findall(r'^Campaign hook: (.+)$', angles, re.M)
    subjects = re.findall(r'^Subject line: (.+)$', angles, re.M)
    if len(hooks) != 3 or len(subjects) != 3 or any(not 10 <= len(h.split()) <= 20 for h in hooks) or any(len(s.split()) != 2 or s != s.lower() for s in subjects):
        raise ValueError('Original campaign hook/subject constraints failed.')
    for item in (index[0], index[2]):
        state = workbench.load(item['project_id'])
        for ref in state['records']['experiment']['additional_artifacts']:
            yaml = local_file(workbench.folder(item['project_id']), ref['path']).read_text()
            for key in ('control_positive_reply_rate', 'variant_positive_reply_rate', 'winner', 'confidence', 'decision'):
                if not re.search(r'^  ' + key + r': null$', yaml, re.M):
                    raise ValueError('Experiment contains invented result fields.')
    command_count = 0
    for name in ('functional-commands.json', 'authorization-commands.json', 'execution-commands.json', 'resume-and-archive-checks.json'):
        summary = json.loads((BASE / name).read_text())
        raw = json.loads(gzip.decompress((BASE / summary[0]['raw_capture']).read_bytes()))
        if len(summary) != len(raw):
            raise ValueError('CLI capture count changed.')
        for i, (receipt, capture) in enumerate(zip(summary, raw)):
            if (receipt['raw_index'] != i or receipt['argv'] != capture['argv']
                    or receipt['returncode'] != capture['returncode']
                    or receipt['stderr'] != capture['stderr']
                    or receipt['stdout_sha256'] != hashlib.sha256(capture['stdout'].encode()).hexdigest()):
                raise ValueError('Actual CLI capture binding changed.')
            if capture['returncode'] != capture.get('expected_returncode', 0):
                raise ValueError('Unexpected CLI functional failure.')
        command_count += len(raw)
    return {'status': 'PASS', 'overall_readiness': 'PARTIAL', 'preservation': preservation,
        'projects': outcomes, 'applications': sum(record_states.values()), 'application_statuses': dict(record_states),
        'distinct_original_skills': len(all_skills), 'distinct_complete_text_methods': len(complete_skills),
        'distinct_partial_methods': len(partial_skills),
        'handoffs': sum(v['workflow']['handoffs'] for v in outcomes.values()),
        'final_contributions': sum(v['workflow']['final_contributions'] for v in outcomes.values()),
        'captured_cli_commands': command_count,
        'hook_word_counts': [len(h.split()) for h in hooks],
        'limits': 'Structural integrity and selected format only; same-model GTM evaluation is not independent or commercial proof.'}


if __name__ == '__main__':
    try:
        print(json.dumps(validate(), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print('Phase 7 evidence error: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
