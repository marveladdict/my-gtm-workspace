#!/usr/bin/env python3
"""Beginner-friendly, offline entry point. All commands are read-only."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hub.engine import Hub, markdown, clean


def main(argv=None):
    parser = argparse.ArgumentParser(description='GTM Skills Hub: discover, plan, and learn. Never executes imported skills.')
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('discover', 'plan', 'learn', 'demo', 'browse', 'review', 'review-template', 'validate'):
        child = sub.add_parser(command)
        child.add_argument('--json', action='store_true', help='Print structured JSON rather than Markdown.')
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
    args = parser.parse_args(argv)
    try:
        hub = Hub()
        if args.command == 'discover':
            result = hub.discover(args.request, args.limit)
        elif args.command == 'plan':
            context = json.loads(args.context.read_text()) if args.context else None
            result = hub.plan(args.request, context)
        elif args.command == 'learn':
            result = hub.learn(args.track)
        elif args.command == 'demo':
            result = hub.demo()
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
            result = {'kind': 'validation', 'status': 'passed', 'skills': len(hub.rows), 'tracks': len(hub.learning['tracks']),
                      'checks': ['Phase 2 validator', 'catalog integrity and inactivity', 'taxonomy/learning references', 'nine-stage fictional demo'],
                      'not_verified': ['runtime execution', 'external connectivity', 'source authenticity', 'licensing']}
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif result['kind'] == 'browse':
            print('# Inactive skill browser\n\n' + result['notice'] + '\n')
            for row in result['skills']:
                print(f"- {clean(row['name'])} (`{row['id']}`) — {row['category']}; {row['quality']}; {row['path']}")
            print(f"\n{result['count']} references. Nothing activated or executed.")
        elif result['kind'] == 'validation':
            print(f"PASS: {result['skills']} inactive catalog records; {result['tracks']} learning tracks; Phase 2 and hub checks passed.")
            print('Runtime, integrations, authenticity, and licensing remain unverified.')
        else:
            print(markdown(result), end='')
        return 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        print('Cannot complete local request: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
