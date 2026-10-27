#!/usr/bin/env python3
"""Plain-English entry point for the offline GTM workbench."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hub.workbench import Workbench


def pairs(items, label):
    result = {}
    for item in items:
        key, separator, value = item.partition('::')
        if not separator or not key.strip() or not value.strip() or key in result:
            raise ValueError(f'{label} expects distinct KEY::EXCERPT values.')
        result[key] = value
    return result


def render(result):
    if isinstance(result, str):
        return result
    if isinstance(result, list):
        return '\n'.join(f'{r["project_id"]}  {r["status"]}  {r.get("objective", r.get("error", ""))}' for r in result) or 'No saved projects. Use start.'
    if result.get('kind') == 'authorization_guidance':
        return '\n'.join(['Authorization: ' + result['state'], 'Project: ' + result['project_id'],
            'Grant: ' + str(result['authorization_id'] or 'not registered'),
            'Expires: ' + str(result['expires_at'] or 'a trusted reviewer must register a future expiry'),
            result['reason'], 'Excluded: ' + ', '.join(result['excluded']),
            *[s['skill'] + ' — SHA-256 ' + s['source_sha256'] for s in result['skills']],
            'Separate confirmations: ' + json.dumps(result['separate_confirmations']),
            *['Review: ' + item for item in result['review_checklist']], result['notice']])
    if result.get('kind') == 'approval_request_not_authority':
        return '\n'.join(['Approval request saved; this is NOT authority.', 'Project: ' + result['run_id'],
            'Brief SHA-256: ' + result['brief_sha256'], 'Design SHA-256: ' + result['design_sha256'],
            *[s['path'] + ' — SHA-256 ' + s['source_sha256'] for s in result['skills']],
            result['review_required'], 'Use authorization PROJECT for the review checklist; --json retains the complete packet.'])
    if 'project_id' in result:
        lines = [f'Project: {result["project_id"]}', f'Status: {result["status"]}', result['objective'],
                 f'Saved revision: {result["revision"]}; recorded steps: {result["completed_steps"]}',
                 'Directory: ' + result['directory'], 'Next: ' + result['next_action']]
        lines.extend('Needs: ' + m for m in result['missing_information'])
        if 'software_readiness' in result:
            lines += ['Software: ' + result['software_readiness']['state'],
                      'Method: ' + result['method_readiness']['state'],
                      'Evidence: ' + ', '.join(k + '=' + v['status'] for k,v in result['evidence_readiness'].items()),
                      'Commercial effectiveness: ' + result['commercial_readiness'],
                      'External integrations: ' + result['external_integrations'],
                      'Authorization: ' + result['authorization_guidance']['state']]
            for pending in result['method_readiness']['checkpoints']:
                lines.append('Decision: ' + pending['step'] + '/' + pending['checkpoint'] + ' — ' + pending['label'] + ' (' + pending['status'] + ')')
                if pending['request']:
                    lines.append('  Request: ' + pending['request']['path'] + ' SHA-256 ' + pending['request']['sha256'])
            for correction in result['corrections']:
                lines.append('Correction ' + correction['id'] + ': ' + correction['corrected'] + '; downstream review=' + str(correction['downstream_review_required']) + '; reauthorization=' + str(correction['reauthorization_required']))
        for clash in result['plan'].get('conflicts', []):
            lines.append('Clarify: ' + clash['explanation'])
        for spec in result['plan']['steps']:
            lines.append(f'{spec["id"]}: {spec["skill"]} | {spec["readiness"]} | {spec["execution_status"]} | after: {", ".join(spec["depends_on"]) or "brief"}')
            if spec['id'] in result.get('artifact_paths', {}):
                lines.append('  Output: ' + result['artifact_paths'][spec['id']])
        if result.get('export_directory'):
            lines.append('Final export: ' + result['export_directory'])
        if result.get('approval_request'):
            lines.append('Approval packet: ' + result['approval_request'])
        if 'recommendations' in result:
            lines.append('Recommendations (not authorized): ' + ', '.join(r['slug'] for r in result['recommendations']['results']))
            lines.append('Next planning edit: setup PROJECT --draft FILE (reviewable design, never approval).')
        return '\n'.join(lines)
    if 'results' in result:
        lines = ['Discovery: ' + result['status']]
        lines.extend('Clarify: ' + c['explanation'] for c in result.get('conflicts', []))
        for row in result['results']:
            use = row['instruction_use']
            lines.extend([f'\n{row["slug"]} — {row["name"]}', '  Contributes: ' + (row['description'] or 'Inspect original method.'),
                '  Selected because: ' + '; '.join(row['why']),
                f'  Local scope: {use["classification"]}, {use["reasoning_scope"]}',
                '  Missing resources: ' + json.dumps(use['required_resources']),
                '  Permission: every new run needs a matching registry grant.',
                '  Complements: ' + ', '.join(r['name'] for r in row['alternatives_and_complements'])])
        return '\n'.join(lines)
    return json.dumps(result, indent=2, ensure_ascii=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline GTM workbench. Python manages evidence; Codex applies original Markdown. Start with start, resume, discover, add-step, approval-request, authorize, begin, record, finalize.')
    parser.add_argument('--json', action='store_true')
    sub = parser.add_subparsers(dest='command')
    start = sub.add_parser('start', help='Create an isolated project with plain-English inputs.')
    start.add_argument('--json', action='store_true', default=argparse.SUPPRESS)
    start.add_argument('objective', nargs='?')
    start.add_argument('--business', default='')
    start.add_argument('--constraints', default='')
    start.add_argument('--fictional', action='store_true')
    listing = sub.add_parser('list', help='List saved IDs and next-state summaries.')
    listing.add_argument('--json', action='store_true', default=argparse.SUPPRESS)
    for command in ('resume', 'review', 'plan', 'overview', 'setup', 'checkpoint', 'answer', 'correct', 'authorization', 'discover', 'clarify', 'info', 'add-step', 'approval-request', 'authorize', 'begin', 'record', 'synthesis', 'finalize', 'report', 'export', 'validate', 'seal-run'):
        child = sub.add_parser(command)
        child.add_argument('--json', action='store_true', default=argparse.SUPPRESS)
        child.add_argument('project')
        if command == 'setup':
            child.add_argument('--draft', required=True, help='Reviewed JSON workflow_draft_not_authority; selection still uses real discovery.')
        if command == 'checkpoint':
            child.add_argument('step'); child.add_argument('checkpoint_id')
            child.add_argument('--request', required=True); child.add_argument('--by', required=True)
            child.add_argument('--retry', action='store_true')
        if command == 'answer':
            child.add_argument('step'); child.add_argument('checkpoint_id')
            child.add_argument('--request-hash', required=True); child.add_argument('--response', required=True)
            child.add_argument('--decision', choices=['approved','rejected'], required=True)
            child.add_argument('--by', required=True); child.add_argument('--evidence-id', required=True)
        if command == 'correct':
            child.add_argument('step'); child.add_argument('correction_id')
            for name in ('artifact','sha256','original','corrected','reason','by'):child.add_argument('--'+name, required=True)
            child.add_argument('--kind', choices=['annotation','assumption'], default='annotation')
        if command == 'discover':
            child.add_argument('--query')
        if command == 'clarify':
            child.add_argument('objective')
        if command == 'info':
            child.add_argument('--key', required=True)
            child.add_argument('--value', required=True)
        if command == 'add-step':
            child.add_argument('step')
            child.add_argument('--skill', required=True)
            child.add_argument('--why', required=True)
            child.add_argument('--query')
            child.add_argument('--after', action='append', default=[])
            child.add_argument('--requires', action='append', default=['business'])
            child.add_argument('--expects', required=True)
            child.add_argument('--handoff', required=True)
        if command == 'authorize':
            child.add_argument('--id', required=True)
        if command in ('begin', 'record'):
            child.add_argument('step')
        if command == 'record':
            child.add_argument('--ack-correction', action='append', default=[])
            child.add_argument('--artifact', action='append', default=[], help='Additional filename within the step inbox; saved and hashed.')
            child.add_argument('--evaluation', required=True)
            child.add_argument('--method', action='append', default=[], help='REQUIREMENT::literal output excerpt; repeat for original requirements.')
            child.add_argument('--uses', action='append', default=[], help='PRODUCER::literal downstream excerpt; repeat for each dependency.')
            child.add_argument('--status', choices=['PASS', 'PARTIAL', 'BLOCKED', 'FAIL'], default='PASS')
            child.add_argument('--incomplete', action='append', default=[])
        if command == 'finalize':
            child.add_argument('--synthesis', action='store_true', help='Record Codex-authored inbox/final/strategy.md instead of a verbatim assembly.')
            child.add_argument('--uses', action='append', default=[])
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        print('\nFirst project: python3 -B scripts/workbench.py start "Define an ICP" --business "Fictional SaaS ..." --fictional')
        return 0
    try:
        workbench = Workbench(Path(__file__).resolve().parents[1])
        command = args.command
        if command == 'start':
            objective = args.objective or input('What GTM outcome do you need? ').strip()
            business = args.business or (input('Describe the fictional business: ').strip() if not args.objective else '')
            result = workbench.start(objective, business, args.constraints, args.fictional)
        elif command == 'list':
            result = workbench.list()
        elif command in ('resume', 'review', 'plan'):
            result = workbench.status(args.project)
        elif command == 'setup':
            result = workbench.setup(args.project, json.loads(Path(args.draft).read_text(encoding='utf-8')))
        elif command == 'checkpoint':
            result = workbench.checkpoint(args.project, step=args.step, checkpoint=args.checkpoint_id,
                request=args.request, by=args.by, retry=args.retry)
        elif command == 'answer':
            result = workbench.answer(args.project, step=args.step, checkpoint=args.checkpoint_id,
                request_hash=args.request_hash,response=args.response,decision=args.decision,by=args.by,evidence_id=args.evidence_id)
        elif command == 'correct':
            result = workbench.correct(args.project, correction_id=args.correction_id,step=args.step,
                artifact=args.artifact,expected_hash=args.sha256,original=args.original,corrected=args.corrected,
                reason=args.reason,by=args.by,kind=args.kind)
        elif command == 'discover':
            result = workbench.discover(args.project, args.query)
        elif command == 'clarify':
            result = workbench.update(args.project, command, objective=args.objective)
        elif command == 'info':
            result = workbench.update(args.project, command, key=args.key, value=args.value)
        elif command == 'add-step':
            spec = {'id': args.step, 'skill': args.skill, 'reason': args.why, 'depends_on': args.after,
                    'requires': args.requires, 'expects': args.expects, 'handoff_contract': args.handoff}
            result = workbench.update(args.project, command, spec=spec, query=args.query)
        elif command == 'approval-request':
            result = workbench.approval_request(args.project)
        elif command == 'authorize':
            result = workbench.authorize(args.project, args.id)
        elif command == 'begin':
            result = workbench.begin(args.project, args.step)
        elif command == 'record':
            methods = [{'requirement': k, 'output_excerpt': v} for k, v in pairs(args.method, '--method').items()]
            result = workbench.record(args.project, args.step, evaluation=args.evaluation, methods=methods,
                    uses=pairs(args.uses, '--uses'), status=args.status, incomplete=args.incomplete, artifacts=args.artifact,
                    ack_corrections=args.ack_correction)
        elif command == 'finalize':
            result = workbench.finalize(args.project, synthesis=args.synthesis, uses=pairs(args.uses, '--uses'))
        elif command == 'seal-run':
            result = workbench.seal_run(args.project)
        else:
            result = getattr(workbench, command)(args.project)
        print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else render(result))
        return 0
    except (ValueError, PermissionError, OSError, KeyError, TypeError, UnicodeError, EOFError) as error:
        print('Workbench error: ' + str(error) + '\nUse resume PROJECT for the next action; use --help for command syntax.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
