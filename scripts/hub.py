#!/usr/bin/env python3
"""Beginner-friendly, offline entry point. All commands are read-only."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hub.engine import Hub, markdown, clean


def main(argv=None):
    parser = argparse.ArgumentParser(description='GTM Skills Hub: discover, plan Codex workflows, check saved evidence, and inspect reviews. Codex applies reviewed Markdown in chat; this CLI never interprets it.')
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('workflow-plan', 'workflow-check', 'discover', 'plan', 'learn', 'demo', 'browse', 'review', 'review-template', 'skill-use', 'pilot', 'execute-approved', 'icp-brief', 'icp-check', 'validate'):
        child = sub.add_parser(command)
        child.add_argument('--json', action='store_true', help='Print structured JSON rather than Markdown.')
        if command == 'workflow-plan':
            child.add_argument('request')
            child.add_argument('--brief', type=Path)
            child.add_argument('--design', type=Path, help='Codex-selected discovery queries and dependency DAG; no execution.')
            child.add_argument('--authorization', help='ID in the reviewed workflow authorization registry; never inferred from past runs.')
            child.add_argument('--run-id', help='Identity of this specific new run.')
            child.add_argument('--run-dir', type=Path, help='Exact directory authorized for the new run.')
        if command == 'workflow-check':
            child.add_argument('run_dir', type=Path)
        if command in ('discover', 'plan'):
            child.add_argument('request', help='Describe a GTM task in quotes.')
        if command == 'discover':
            child.add_argument('--limit', type=int, default=5)
        if command == 'plan':
            child.add_argument('--context', type=Path, help='Optional fictional context JSON; see examples/fictional-saas.json.')
        if command == 'learn':
            child.add_argument('--track', choices=['foundations', 'data', 'outbound', 'automation', 'agency'])
        if command == 'browse':
            child.add_argument('--category')
        if command in ('review', 'review-template'):
            child.add_argument('identifier', help='Stable skill ID or directory slug.')
        if command == 'review':
            child.add_argument('--packet', type=Path, help='Read an optional review packet; never changes approval state.')
        if command == 'skill-use':
            child.add_argument('identifier', nargs='?', help='Optional stable ID or slug. Omit for all 158 classifications.')
        if command in ('pilot', 'execute-approved'):
            child.add_argument('identifier', help='Reviewed candidate ID or slug; only icp-definer has a Phase 4 adapter binding.')
            child.add_argument('--input', type=Path, help='Fictional input JSON; defaults to the HarborOps example.')
        if command == 'icp-brief':
            child.add_argument('description', help='Any new fictional business description, without prewritten segments.')
            child.add_argument('--fictional', action='store_true', help='Confirm the description is invented, not client/company data.')
        if command == 'icp-check':
            child.add_argument('--brief', type=Path, required=True)
            child.add_argument('--response', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        hub = Hub()
        if args.command == 'workflow-plan':
            from hub.multi_skill import prepare
            result = prepare(hub, args.request,
                             json.loads(args.brief.read_text()) if args.brief else None,
                             json.loads(args.design.read_text()) if args.design else None,
                             authorization_id=args.authorization, run_id=args.run_id, run_dir=args.run_dir)
        elif args.command == 'workflow-check':
            from hub.multi_skill import check_run
            result = check_run(hub, args.run_dir)
        elif args.command == 'skill-use':
            from hub.skill_use import report
            result = report(hub.skill_use_reviews, args.identifier)
        elif args.command == 'icp-brief':
            from hub.native_icp import prepare_brief
            result = prepare_brief(args.description, args.fictional)
        elif args.command == 'icp-check':
            from hub.native_icp import validate_response
            result = validate_response(json.loads(args.brief.read_text()), json.loads(args.response.read_text()))
        elif args.command == 'discover':
            result = hub.discover(args.request, args.limit)
        elif args.command == 'plan':
            context = json.loads(args.context.read_text()) if args.context else None
            result = hub.plan(args.request, context)
        elif args.command == 'learn':
            result = hub.learn(args.track)
        elif args.command == 'demo':
            result = hub.demo()
        elif args.command in ('pilot', 'execute-approved'):
            from hub.pilot import pilot, execute_approved
            data = json.loads(args.input.read_text()) if args.input else None
            if args.command == 'pilot':
                result = pilot(hub, args.identifier, data)
            else:
                data = data if data is not None else json.loads((hub.root / 'examples/harborops-icp-pilot.json').read_text())
                result = execute_approved(hub, args.identifier, data)
        elif args.command == 'browse':
            rows = [hub.describe(row) for row in hub.rows if args.category is None or row['category'] == args.category]
            if not rows:
                raise ValueError('No catalog category matches. Run browse without --category to inspect all records.')
            result = {'kind': 'browse', 'count': len(rows), 'skills': rows, 'notice': 'All listed references are inactive.'}
        elif args.command in ('review', 'review-template'):
            packet = json.loads(args.packet.read_text()) if args.command == 'review' and args.packet else None
            result = hub.review(args.identifier, packet)
            if args.command == 'review-template':
                print(json.dumps(result['packet'], indent=2))
                return 0
        else:
            # Reuse the existing Phase 2 validation instead of duplicating its static audit.
            from scripts.catalog import validate
            errors = validate()
            if errors:
                raise ValueError('; '.join(errors))
            demo = hub.demo()
            if demo['plan']['status'] != 'planned' or len(demo['plan']['steps']) != 9:
                raise ValueError('Fictional demo did not produce its expected nine-stage plan.')
            from hub.pilot import pilot
            sample = pilot(hub)
            if sample['test_outcome'] != 'passed' or sample['original_skill_review']['status'] != 'blocked':
                raise ValueError('Phase 4 must preserve the fictional demonstration and blocked legacy code adapter.')
            result = {'kind': 'validation', 'status': 'passed', 'skills': len(hub.rows), 'tracks': len(hub.learning['tracks']),
                      'checks': ['Phase 2 validator', 'catalog integrity and installation snapshot', '158 current-hash skill-use reviews', 'separate instruction/tool/external capabilities', 'taxonomy/learning references', 'nine-stage fictional demo', 'legacy code-adapter gate'],
                      'not_verified': ['runtime execution', 'external connectivity', 'source authenticity', 'licensing']}
        if args.json or args.command in ('workflow-plan', 'workflow-check'):
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif args.command == 'skill-use':
            print(result['notice'])
            print(result['rights_notice'])
            print('\nClassifications: ' + json.dumps(result['classification_counts'], sort_keys=True))
            for row in result['reviews']:
                print(f"\n{row['skill_id']} | {row['classification']} | Markdown: {row['capabilities']['instruction_application']}\nRead original: {row['path']}\nSHA-256: {row['skill_sha256']}\nScope: {row['instruction_application'].get('scope', 'not approved')}\nCapabilities: {json.dumps(row['capabilities'], sort_keys=True)}\n{row['notes']}")
            print('\nLocal code/tools and external actions require separate explicit authorization. No skill was applied by this command.')
        elif args.command == 'icp-brief':
            print(result['notice'])
            print('\nIn Codex chat, use:\n\n$fictional-icp-workshop\nFictional business description:\n' + result['description'])
        elif args.command == 'icp-check':
            print('PASS: response structure, exact brief/evidence quotes, and safety declarations checked.')
            print(result['notice'])
        elif result['kind'] == 'browse':
            print('# Inactive skill browser\n\n' + result['notice'] + '\n')
            for row in result['skills']:
                print(f"- {clean(row['name'])} (`{row['id']}`) — {row['category']}; {row['quality']}; {row['path']}")
            print(f"\n{result['count']} references. Nothing activated or executed.")
        elif result['kind'] == 'validation':
            print(f"PASS: {result['skills']} inactive catalog records; {result['tracks']} learning tracks; Phase 2 and hub checks passed.")
            print('Runtime, integrations, authenticity, and licensing remain unverified.')
        elif result['kind'] == 'icp_pilot':
            from hub.pilot import render
            print(render(result), end='')
        else:
            print(markdown(result), end='')
        return 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        print('Cannot complete local request: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
