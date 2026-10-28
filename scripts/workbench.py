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
    if 'project_id' in result:
        lines = [f'Project: {result["project_id"]}', f'Status: {result["status"]}', result['objective'],
                 f'Saved revision: {result["revision"]}; recorded steps: {result["completed_steps"]}',
                 'Directory: ' + result['directory'], 'Next: ' + result['next_action']]
        lines.append('Readiness: ' + json.dumps(result['readiness'], ensure_ascii=False))
        lines.append('Authorization: ' + json.dumps(result['authorization']))
        lines.append('Artifacts: ' + json.dumps(result['artifacts']))
        lines.append('Checkpoint tracking: ' + result['checkpoint_tracking'])
        lines.append('Corrections: ' + json.dumps(result['corrections']))
        if 'recommendations' in result:
            lines.append('Top five recommendations (full list available with --json):')
            lines.append(render({**result['recommendations'], 'results': result['recommendations']['results'][:5]}))
        lines.extend('Needs: ' + m for m in result['missing_information'])
        for clash in result['plan'].get('conflicts', []):
            lines.append('Clarify: ' + clash['explanation'])
        for spec in result['plan']['steps']:
            lines.append(f'{spec["id"]}: {spec["skill"]} | {spec["readiness"]} | {spec["execution_status"]} | after: {", ".join(spec["depends_on"]) or "brief"}')
            lines.extend(['  Why: ' + spec['reason'], '  Expected: ' + spec['expects'],
                          '  Contract: ' + spec['handoff_contract'],
                          '  Permission: ' + spec['authorization'].get('reason', spec['authorization']['status'])])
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
    for command in ('overview', 'prepare', 'checkpoint', 'respond', 'correct', 'evidence', 'resume', 'review', 'plan', 'discover', 'clarify', 'info', 'add-step', 'approval-request', 'authorize', 'begin', 'record', 'synthesis', 'finalize', 'report', 'export', 'validate', 'seal-run'):
        child = sub.add_parser(command)
        child.add_argument('--json', action='store_true', default=argparse.SUPPRESS)
        child.add_argument('project')
        if command == 'prepare':
            child.add_argument('--draft', required=True)
        if command in ('checkpoint', 'respond', 'correct', 'evidence'):
            child.add_argument('--actor', required=True)
        if command == 'checkpoint':
            child.add_argument('step'); child.add_argument('--label', required=True); child.add_argument('--request', required=True)
        if command == 'respond':
            child.add_argument('checkpoint'); child.add_argument('--hash', required=True); child.add_argument('--response', required=True)
            child.add_argument('--decision', required=True, choices=['confirm','revise','block'])
        if command == 'correct':
            for flag in ('artifact','hash','original','corrected','explanation'):
                child.add_argument('--'+flag, required=True)
        if command == 'evidence':
            child.add_argument('--key', required=True); child.add_argument('--status', required=True); child.add_argument('--note', required=True)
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
        elif command == 'prepare':
            result = workbench.prepare_workflow(args.project, json.loads(Path(args.draft).read_text()))
        elif command == 'checkpoint':
            result = workbench.checkpoint(args.project,args.step,args.label,args.request,args.actor)
        elif command == 'respond':
            result = workbench.respond(args.project,args.checkpoint,args.hash,args.response,args.actor,args.decision)
        elif command == 'correct':
            result = workbench.correct(args.project,args.artifact,args.hash,args.original,args.corrected,args.explanation,args.actor)
        elif command == 'evidence':
            result = workbench.evidence_status(args.project,args.key,args.status,args.note,args.actor)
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
                    uses=pairs(args.uses, '--uses'), status=args.status, incomplete=args.incomplete, artifacts=args.artifact)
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
