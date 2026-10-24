#!/usr/bin/env python3
"""Evaluate the real offline CLI against frozen expectations; no dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FROZEN = {'original-cases.json': '52c588b01638e705783ae7f356fe6395b2125a69b0497a1a5ff0a7d8fa0d4528',
          'new-cases.json': '8de09eba488a90924b1796e2781f13ce0e3f12e14d539a94214118930dd3273e'}


def evaluate(label):
    out = HERE / 'results' / label
    out.mkdir(parents=True, exist_ok=True)
    report = {'label': label, 'fixture_sha256': FROZEN, 'groups': {}}
    for filename, checksum in FROZEN.items():
        raw = (HERE / filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != checksum:
            raise ValueError('Frozen expectations changed: ' + filename)
        data = json.loads(raw)
        results = []
        cases = data['cases'] + [dict(id=f'X{i}', request=q, primary_expected=None, expected=[], relevant=[])
                                  for i, q in enumerate(data.get('negative_cases', []), 1)]
        for case in cases:
            args = [sys.executable, '-B', 'scripts/hub.py', 'discover', case['request'], '--limit', '5', '--json']
            process = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
            (out / (case['id'] + '-stdout.json')).write_text(process.stdout)
            if process.stderr:
                (out / (case['id'] + '-stderr.txt')).write_text(process.stderr)
            if process.returncode:
                raise RuntimeError(f"{case['id']} CLI failed: {process.stderr}")
            actual = json.loads(process.stdout)
            selected = [r['slug'] for r in actual['results']]
            rank = selected.index(case['primary_expected']) + 1 if case['primary_expected'] in selected else None
            hits = sorted(set(case['expected']) & set(selected))
            irrelevant = sorted(set(selected) - set(case['relevant']))
            results.append({**case, 'command': args, 'exit_code': process.returncode, 'selected': selected,
                            'primary_rank': rank, 'expected_hits': hits, 'irrelevant': irrelevant,
                            'interpretation': actual['interpretation'],
                            'classifications': {r['slug']: r['instruction_use']['classification'] for r in actual['results']}})
        positive = [r for r in results if r['primary_expected']]
        negative = [r for r in results if not r['primary_expected']]
        def fraction(n, d):
            return {'numerator': n, 'denominator': d, 'percent': round(100*n/d, 2) if d else None}
        metrics = {
            'rank1': fraction(sum(r['primary_rank'] == 1 for r in positive), len(positive)),
            'top5': fraction(sum(r['primary_rank'] is not None for r in positive), len(positive)),
            'required_skill_coverage': fraction(sum(len(r['expected_hits']) for r in positive), sum(len(r['expected']) for r in positive)),
            'irrelevant_recommendations': fraction(sum(len(r['irrelevant']) for r in positive), sum(len(r['selected']) for r in positive)),
            'cases_with_irrelevant': fraction(sum(bool(r['irrelevant']) for r in positive), len(positive)),
            'negative_correct_abstentions': fraction(sum(not r['selected'] for r in negative), len(negative))}
        report['groups'][filename] = {'metrics': metrics, 'cases': results}
    (out / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v['metrics'] for k, v in report['groups'].items()}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('label', choices=['before', 'after'])
    evaluate(parser.parse_args().label)
