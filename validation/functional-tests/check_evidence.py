"""Verify saved evidence and selected output properties, not GTM reasoning.

No model invocation, GTM generation, imported code, network or approval changes.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def main():
    meta = load(BASE / 'run-metadata.json')
    overlay = load(ROOT / 'hub/skill-use-reviews.json')
    candidates = {Path(r['path']).parent.name: r for r in overlay['reviews']
                  if r['classification'] == 'local_complete'}
    names = sum(meta['batches'], [])
    assert len(names) == len(set(names)) == len(candidates) == 42
    assert set(names) == set(candidates)
    required = ['skill_name', 'original_skill_path', 'test_objective',
                'fictional_input', 'relevant_original_instruction_requirements',
                'exact_execution_method', 'actual_output_artifact_path',
                'expected_deliverable', 'evaluation_criteria',
                'evaluation_findings', 'status', 'missing_dependencies',
                'recommended_remediation']
    records = []
    for name in names:
        result = load(BASE / 'results' / (name + '.json'))
        case_path = BASE / 'test-cases' / (name + '.json')
        case = load(case_path)
        assert all(k in result for k in required), name
        assert result['status'] in {'PASS', 'PARTIAL', 'FAIL', 'BLOCKED'}, name
        assert result['execution_attempted'] is True
        assert result['execution_kind'] == 'model_executed_original_markdown'
        assert result['evaluation_kind'] == 'same_model_qualitative_review'
        assert result['source_sha256'] == candidates[name]['skill_sha256']
        assert sha(ROOT / result['original_skill_path']) == result['source_sha256']
        assert result['fictional_input'] == case['fictional_input']
        assert result['test_case_sha256'] == sha(case_path)
        output = ROOT / result['actual_output_artifact_path']
        assert output.is_file() and not output.is_symlink()
        assert output.resolve().is_relative_to(BASE / 'outputs')
        assert sha(output) == result['actual_output_sha256']
        assert len(result['evaluation_findings']) == len(result['evaluation_criteria'])
        assert result['steps_applied']
        for extra in result['extra_output_artifacts']:
            assert sha(BASE / extra) == result['extra_output_sha256'][extra]
        records.append(result)
    assert {p.stem for p in (BASE / 'results').glob('*.json')
            if p.name != 'tracker.json'} == set(names)
    tracker = load(BASE / 'results/tracker.json')
    assert len(tracker['records']) == 42
    counts = {}
    for record in records:
        counts[record['status']] = counts.get(record['status'], 0) + 1
    assert tracker['counts'] == counts
    for rel, digest in meta['protected_hashes'].items():
        assert sha(ROOT / rel) == digest, rel
    assert sha(ROOT / 'hub/skill-use-reviews.json') == meta['review_overlay_sha256']

    checks = {}
    output_dir = BASE / 'outputs'
    body = (output_dir / 'sdr-outbound-rules.md').read_text().split(
        '## Rewritten email — synthetic training copy\n\n')[1].split('\n\n')[0]
    assert 60 <= len(body.split()) <= 90
    checks['sdr_rewrite_words'] = len(body.split())
    dm = (output_dir / 'linkedin-sequence.md').read_text()
    dm_counts = {label: len(body.split()) for label, body in
                 re.findall(r'## (MESSAGE [^\n]+)\n\n([^\n]+)', dm)}
    assert len(dm_counts) == 3 and all(40 <= n <= 70 for n in dm_counts.values())
    checks['linkedin_dm_word_counts'] = dm_counts
    angles = (output_dir / 'campaign-angle-finder.md').read_text()
    hooks = re.findall(r'Hook: “([^”]+)”', angles)
    subjects = re.findall('Subject: ' + chr(96) + '([^' + chr(96) + ']+)' + chr(96), angles)
    assert len(hooks) == len(subjects) == 3
    assert all(10 <= len(h.split()) <= 20 and not h.endswith('?') for h in hooks)
    assert all(len(s.split()) == 2 and s == s.lower() for s in subjects)
    checks['campaign_angle_hook_lengths'] = [len(h.split()) for h in hooks]
    checks['campaign_angle_subjects'] = subjects
    calls = load(BASE / 'test-cases/persona-insights-analysis.json')['fictional_input']['calls']
    quotes = [turn.split(': ', 1)[1] for call in calls
              for turn in call['transcript'].splitlines() if '(rep)' not in turn]
    persona = (output_dir / 'persona-insights-analysis.md').read_text()
    assert len(quotes) == 15 and all(q in persona for q in quotes)
    checks['exact_prospect_utterances_present'] = len(quotes)
    fence = chr(96) * 3
    spin = (output_dir / 'smartlead-spintax.md').read_text().split(
        fence + 'html\n')[1].split('\n' + fence)[0]
    pattern = re.compile(r'(?<!\{)\{([^{}]*\|[^{}]*)\}(?!\})')
    blocks = list(pattern.finditer(spin))
    expanded = []
    for choices in itertools.product(*(m.group(1).split('|') for m in blocks)):
        it = iter(choices)
        expanded.append(pattern.sub(lambda match: next(it), spin))
    assert len(expanded) == 8
    for text in expanded:
        for token in ['{{first_name}}', '{{company_name}}', '%signature%', '12',
                      'source-linked owner list']:
            assert text.count(token) == 1, token
    assert all(text in (output_dir / 'smartlead-spintax-expansions.txt').read_text()
               for text in expanded)
    checks['spintax_expansions_and_immutable_tokens'] = len(expanded)
    discovery = load(BASE / 'results/discovery/summary.json')
    assert discovery['tests'] == 8
    for case in discovery['cases']:
        raw = load(BASE / case['raw_stdout'])
        assert [r['slug'] for r in raw['results']] == case['selected']
        expected_rank = (case['selected'].index(case['primary_expected']) + 1
                         if case['primary_expected'] in case['selected'] else None)
        assert expected_rank == case['primary_rank']
    checks['discovery_raw_outputs_verified'] = 8
    result = {
        'status': 'passed', 'individual_records': 42, 'status_counts': counts,
        'protected_files_unchanged': len(meta['protected_hashes']),
        'review_overlay_restored': True, 'artifact_properties': checks,
        'notice': 'Verifies evidence integrity and selected output properties, not '
                  'semantic correctness, market truth, independent replication, '
                  'licensing, native auto-discovery or external behavior.'
    }
    (BASE / 'results/checks/evidence-check.json').write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
