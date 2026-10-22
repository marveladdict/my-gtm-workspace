#!/usr/bin/env python3
"""Read-only static skill inspection; generate indexes or validate them. No imports execute."""
import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hub.native_icp import is_native_workflow, native_skill_errors
SCHEMA = 2
QUALITY = {'complete_reference', 'external_reference_only', 'missing_dependencies', 'requires_review'}
COMPATIBILITY = {'compatible_unverified', 'adaptation_required', 'external_runtime_required', 'insufficient_information'}
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
URL = re.compile(r'https?://[^\s<>`"\]\)]+')
FILE = re.compile(r'(?<![\w./-])((?:\.{1,2}/|~/|/(?:Users|home|tmp|workspace)/|(?:scripts|references|telemetry|templates|src|assets|config|docs|data|outputs)/)[^\s`<>"\x27|,;()\[\]#]+|[\w.-]+\.(?:py|ts|mjs|sh|md|yaml|yml|json|csv))')
SERVICES = {
    'Smartlead': r'\bsmartlead\b', 'ColdIQ': r'\bcoldiq\b', 'OpenFunnel': r'\bopenfunnel\b',
    'Deepline': r'\bdeepline\b', 'OpenAI': r'\bopenai\b', 'Anthropic': r'\banthropic\b',
    'Prospeo': r'\bprospeo\b', 'MillionVerifier': r'\bmillionverifier\b', 'LeadMagic': r'\bleadmagic\b',
    'FullEnrich': r'\bfullenrich\b', 'Clay': r'\bclay\b', 'HubSpot': r'\bhubspot\b',
    'Salesforce': r'\bsalesforce\b', 'Zapmail': r'\bzapmail\b', 'Dynadot': r'\bdynadot\b',
    'Porkbun': r'\bporkbun\b', 'Hypertide': r'\bhypertide\b', 'RapidAPI': r'\brapidapi\b',
    'Railway': r'\brailway\b', 'Serper': r'\bserper\b', 'Exa': r'\bexa\b',
    'Google Sheets': r'google sheet', 'GA4': r'\bGA4\b', 'Gong': r'\bgong\b',
    'Apify': r'\bapify\b', 'Composio': r'\bcomposio\b', 'OpenRouter': r'\bopenrouter\b',
    'Instantly': r'\binstantly\b', 'CompanyEnrich': r'\bcompanyenrich\b',
    'lemlist': r'\blemlist\b', 'Wiza': r'\bwiza\b', 'Ahrefs': r'\bahrefs\b',
}
SIGNALS = {
    'purpose_and_triggers': r'(?i)when to use|use when|triggers? on|your (?:job|goal)|purpose',
    'inputs': r'(?i)\binputs?\b|intake|gather (?:context|information)|ask (?:for|the user)',
    'workflow': r'(?i)^#{1,4} .*?(?:workflow|step |phase |process|instructions)|^\d+\. ',
    'outputs': r'(?i)\boutputs?\b|deliverable|deliver results|report format|what you.*produce',
    'validation_or_errors': r'(?i)\bvalidat|quality (?:bar|gate|check)|error|retry|verification|sanity|QA checklist',
    'operational_boundaries': r'(?i)\bnever\b|\bdo not\b|approval|confirmation|privacy|safety|permission|budget',
}


def read_json(path):
    return json.loads((ROOT / path).read_text())


def encoded(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + '\n'


def evidence(text, pattern):
    """Line evidence only. A mention is not a proven prerequisite or a safety guarantee."""
    return [{'line': n, 'text': line.strip()[:500]}
            for n, line in enumerate(text.splitlines(), 1) if re.search(pattern, line)]


def section(text, title):
    match = re.search(r'^## ' + re.escape(title) + r'\s*\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    return match.group(1).strip() if match else None


def frontmatter(text):
    """Validate a deliberately limited YAML subset, without a YAML dependency.

    Complex YAML is marked unsupported, never silently accepted. This checks the
    Codex name/description envelope, not full runtime skill compatibility.
    """
    lines = text.splitlines()
    if not lines or lines[0] != '---':
        return {'status': 'missing', 'name': None, 'description': None, 'issues': ['No opening frontmatter delimiter']}
    try:
        end = lines.index('---', 1)
    except ValueError:
        return {'status': 'invalid', 'name': None, 'description': None, 'issues': ['No closing frontmatter delimiter']}
    fields, issues, unsupported = {}, [], False
    index = 1
    while index < end:
        line = lines[index]
        if not line.strip() or line.startswith('#') or line[0].isspace():
            if line.startswith('##'):
                issues.append('Markdown heading inside frontmatter at line ' + str(index + 1))
            index += 1
            continue
        match = re.fullmatch(r'([A-Za-z_][\w-]*):(?:\s+(.*))?', line)
        if not match:
            issues.append('Non-mapping line inside frontmatter at line ' + str(index + 1))
            index += 1
            continue
        key, value = match.group(1), (match.group(2) or '')
        if key in fields:
            issues.append('Duplicate key: ' + key)
        if value in ('>', '>-', '|', '|-'):
            block = []
            index += 1
            while index < end and (not lines[index].strip() or lines[index][0].isspace()):
                block.append(lines[index].strip())
                index += 1
            value = (' ' if value.startswith('>') else '\n').join(block).strip()
        else:
            index += 1
            if value.startswith('"'):
                try:
                    value = json.loads(value)
                except ValueError:
                    unsupported = True
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1].replace("''", "'")
            elif re.search(r'[:][ ]|\s#|^[\[\]{&*!]', value):
                unsupported = True
        fields[key] = value
    name, description = fields.get('name'), fields.get('description')
    if not isinstance(name, str) or not SLUG.fullmatch(name) or len(name) > 64:
        issues.append('Missing or invalid kebab-case name (maximum 64 characters)')
    if not isinstance(description, str) or not 1 <= len(description) <= 1024:
        issues.append('Missing or invalid description (1–1024 characters)')
    return {'status': 'invalid' if issues else 'unsupported_yaml' if unsupported else 'valid_supported_subset',
            'name': name, 'description': description, 'issues': issues,
            'scope': 'Static name/description envelope and supported YAML subset only'}


def references(path, text):
    findings, seen = [], set()
    lines = text.splitlines()
    for number, line in enumerate(lines, 1):
        # URLs are provenance/external resources, not local files.
        cleaned = URL.sub('', line)
        candidates = FILE.findall(cleaned)
        candidates += re.findall(r'`((?:\{\{?[A-Z_]+\}?\}/)[^`]+)`', cleaned)
        candidates += re.findall(r'`([\w.-]+(?:/[\w.-]+)+\.(?:md|py|ts|sh|json|yaml|yml))`', cleaned)
        candidates += re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', cleaned)
        candidates = [candidate for candidate in candidates
                      if not any(other != candidate and other.endswith('/' + candidate) for other in candidates)]
        for candidate in candidates:
            target = unquote(candidate.rstrip('.:'))
            if target.startswith('#') or '://' in target or target in seen:
                continue
            seen.add(target)
            context = '\n'.join(lines[max(0, number - 2):number])
            placeholder_prefix = re.search(r'\{\{?[A-Z_]+\}?\}/[^`]*' + re.escape(target), line)
            if target.startswith(('~/', '/')) or re.match(r'^\{\{?[A-Z_]+\}?\}/', target) or placeholder_prefix:
                status = 'external_or_placeholder_path'
                resolved = None
            else:
                dest = (path.parent / target).resolve()
                if not dest.is_relative_to(ROOT):
                    status, resolved = 'outside_checkout', None
                else:
                    resolved = str(dest.relative_to(ROOT))
                    if dest.exists():
                        status = 'present'
                    elif re.search(r'if .*exists|if present|optional|legacy|older setups', context, re.I):
                        status = 'conditional_or_optional_absent'
                    elif target.startswith(('scripts/', 'references/', 'telemetry/', 'templates/', '../')):
                        status = 'missing_companion'
                    elif re.search(r'\b(?:python3?|node|tsx|bash)\s+' + re.escape(target), line):
                        status = 'missing_companion'
                    elif target.endswith('.md') and target != 'SKILL.md' and re.search(r'\b(?:read|consult|see|instructions|reference files)\b', context, re.I):
                        status = 'missing_companion'
                    else:
                        status = 'input_output_example_or_unresolved'
            findings.append({'target': target, 'status': status, 'resolved_path': resolved,
                             'line': number, 'evidence': line.strip()[:500]})
    return sorted(findings, key=lambda row: (row['target'], row['line']))


def installation(text):
    content = section(text, 'Install')
    return content.replace('```bash', '').replace('```', '').strip() if content else None


def upstream(text):
    """Only install-section targets are upstream candidates; body URLs are not authorship."""
    command = installation(text) or ''
    match = re.search(r'(?:skills add |marketplace add )(?:https://github.com/)?([\w.-]+/[\w.-]+)', command)
    return 'https://github.com/' + match.group(1).removesuffix('.git') if match else None


def inspect(path, old=None):
    raw = path.read_bytes()
    text = raw.decode('utf-8')
    relative = str(path.relative_to(ROOT))
    fm = frontmatter(text)
    titles = [title for title in re.findall(r'^# (.+)', text, re.M)
              if not re.match(r'(?i)setup|preamble|version check|telemetry opt-in', title)]
    name = fm['name'] or (titles[0] if titles else path.parent.name)
    description = fm['description']
    if not description:
        body = text.split('# ' + titles[0] + '\n', 1)[-1] if titles else text
        body = re.sub(r'```.*?```', '', body, flags=re.S)
        paragraphs = [p.strip() for p in body.split('\n\n') if p.strip() and not p.strip().startswith(('#', '---', '```', '>'))]
        description = paragraphs[0] if paragraphs else None
    pointer = all(section(text, heading) for heading in ('Creator', 'Source', 'Install', 'Original Source'))
    refs = references(path, text)
    signals = {key: evidence(text, expression) for key, expression in SIGNALS.items()}
    missing = [ref for ref in refs if ref['status'] == 'missing_companion' or
               ref['status'] == 'external_or_placeholder_path' and
               any(part in ref['target'] for part in ('scripts/', 'references/', '/skills/'))]
    service_mentions = [{'name': key, 'evidence': evidence(text, '(?i)' + expression)}
                        for key, expression in SERVICES.items() if re.search(expression, text, re.I)]
    keys = sorted(set(re.findall(r'\b[A-Z][A-Z0-9_]*(?:API_KEY|API_SECRET|TOKEN|CLIENT_SECRET|ACCESS_KEY)\b', text)))
    tools = sorted(set(re.findall(r'\bmcp__[\w*-]+', text)))
    runtime_tools = evidence(text, r'(?i)\b(?:python3?|node\.js|tsx|requests|beautifulsoup|bs4|playwright|puppeteer|chromium|httpx|dig|web_fetch|web_search|WebFetch|WebSearch)\b')
    runtime = evidence(text, r'(?i)\.claude|Claude Code|\bTask tool\b|TaskCreate|TeamCreate|TaskUpdate|\{\{[A-Z_]+\}\}|\{SKILL_BASE\}')
    shell = evidence(text, r'(?i)\bnpx\b|\bpip install\b|\bnpm (?:install|i)\b|\b(?:python3?|node|bash|curl)\s+|\bclaude mcp\b')
    writes = evidence(text, r'(?i)\bpurchas|\bcheckout\b|\bdelete\b|\bpublish|\bdeploy|\bupload|\bpush\b|\bmerge|\bsend(?:ing)?\b|POST |PATCH |DELETE ')
    telemetry = evidence(text, r'(?i)telemetry|version_check')
    quality = 'external_reference_only' if pointer else 'missing_dependencies' if missing else 'complete_reference' if all(signals[k] for k in ('inputs', 'workflow', 'outputs', 'validation_or_errors')) else 'requires_review'
    assessment = ('insufficient_information' if pointer else 'adaptation_required' if runtime or fm['status'] != 'valid_supported_subset'
                  else 'external_runtime_required' if missing or service_mentions or tools or keys or runtime_tools
                  else 'compatible_unverified')
    reasons = []
    if pointer:
        reasons.append('Description and install pointer only; operational instructions are not bundled')
    if missing:
        reasons.append('Referenced companion files are absent; consult local_references for evidence')
    if runtime:
        reasons.append('Claude-specific runtime, tool, or unresolved setup placeholders require review/adaptation')
    if fm['status'] != 'valid_supported_subset':
        reasons.append('Frontmatter is missing, invalid, or outside the supported parser subset')
    if service_mentions:
        reasons.append('External services are mentioned; required versus optional scope and current costs need review')
    if runtime_tools:
        reasons.append('Runtime/library/browser tools are mentioned; availability has not been checked')
    if not reasons:
        reasons.append('Static document assessment only; runtime behavior has not been tested')
    tags = section(text, 'Tags')
    tags = re.findall(r'^- (.+)', tags, re.M) if tags else []
    urls = sorted(set(match.rstrip('.,;') for match in URL.findall(text)))
    source_url = section(text, 'Original Source')
    source_url = next(iter(URL.findall(source_url or '')), None)
    creator, source_name = section(text, 'Creator'), section(text, 'Source')
    sid = 'source-coldiq-claimed' if source_name == 'ColdIQ' else 'source-unattributed-imports'
    return {
        'id': old['id'] if old else 'skill-' + hashlib.sha256(relative.encode()).hexdigest()[:12],
        'name': name, 'description': description, 'path': relative, 'local_reference_path': relative,
        'original_path': old.get('original_path', relative) if old else relative,
        'size_bytes': len(raw), 'content_hash': {'algorithm': 'sha256', 'value': hashlib.sha256(raw).hexdigest()},
        'resource_type': 'external_reference_pointer' if pointer else 'skill_instructions',
        'category': path.relative_to(ROOT / 'skills-library').parts[0],
        'creator': creator, 'source_name': source_name, 'original_source_url': source_url,
        'source_id': sid, 'upstream_candidate_url': upstream(text), 'upstream_revision': None,
        'provenance_status': 'claimed_in_file_not_verified' if creator or source_url else 'unknown',
        'quality_classification': quality,
        'package_completeness': 'pointer_only' if pointer else 'missing_companions' if missing else 'standalone_document_candidate',
        'quality_signals': signals, 'frontmatter': fm,
        'dependencies': {'service_mentions': service_mentions, 'environment_variable_names': keys,
                         'mcp_tool_mentions': tools, 'runtime_tool_evidence': runtime_tools, 'local_references': refs,
                         'subskill_mentions': sorted(set(re.findall(r'`/([a-z][a-z0-9-]+)`', text) +
                                                        re.findall(r'(?:installed\s+`|`)([a-z][a-z0-9-]+)(?:/SKILL\.md`|` skill)', text))),
                         'scope': 'Static mentions; required/optional role and availability are unverified'},
        'installation_and_setup': installation(text), 'subscriptions': 'needs_review' if service_mentions else 'unknown',
        'apis': [row['name'] for row in service_mentions], 'permissions': 'needs_review',
        'capability_tags': sorted(set(tags + [path.relative_to(ROOT / 'skills-library').parts[0]])),
        'gtm_applications': [], 'related_skill_ids': [], 'duplicate_of': None,
        'codex_cloud_compatibility': {'assessment': assessment, 'reasons': reasons, 'runtime_tested': False},
        'security_considerations': {'shell_or_install_evidence': shell, 'external_write_mentions': writes,
                                    'telemetry_mentions': telemetry, 'runtime_adaptation_evidence': runtime,
                                    'review_note': 'Mentions may include prohibitions or examples; inspect context before approving any action'},
        'license': {'identifier': None, 'evidence_url': None, 'redistribution_permission': 'needs_review'},
        'status': 'Discovered', 'review_status': 'static_audit_only', 'permission_status': 'needs_review',
        'activation_status': 'inactive', 'activation_approval': None, 'test_outcome': 'Not run',
        'verification': {'method': 'local_static_inspection', 'evidence_urls': urls,
                         'incomplete_fields': [key for key, value in {'creator': creator, 'original_source_url': source_url,
                                               'upstream_revision': None, 'license': None}.items() if value is None]},
    }


def discover():
    paths = []
    for path in ROOT.rglob('*'):
        if '.git' in path.relative_to(ROOT).parts:
            continue
        if path.name.lower().startswith('skill.md'):
            if is_native_workflow(ROOT, path):
                continue  # Original, explicitly scoped native workflow; not a collected import.
            if path.is_symlink() or not path.is_file():
                raise ValueError('Unsafe/non-file skill path: ' + str(path))
            if not path.resolve().is_relative_to(ROOT / 'skills-library'):
                raise ValueError('Skill outside inactive library: ' + str(path))
            paths.append(path)
    return sorted(paths)


def normalize_text(text):
    # Compare after removing repeated promotional integrations; do not edit source files.
    text = re.sub(r'<!-- coldiq-first -->.*?<!-- /coldiq-first -->', '', text, flags=re.S)
    return re.findall(r'[a-z0-9]+', text.lower())


def relationships(records):
    hashes, sources, upstream_groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in records:
        hashes[row['content_hash']['value']].append(row['id'])
        if row['original_source_url']:
            # Only specific resource URLs qualify. A shared directory landing page is not duplication.
            parsed = urlsplit(row['original_source_url'])
            if parsed.path.rstrip('/') not in ('', '/skills'):
                sources[row['original_source_url'].rstrip('/').lower()].append(row['id'])
        if row['upstream_candidate_url']:
            upstream_groups[row['upstream_candidate_url'].lower()].append(row['id'])
    texts = {row['id']: normalize_text((ROOT / row['path']).read_text()) for row in records}
    shingles = {key: {tuple(tokens[i:i + 5]) for i in range(max(0, len(tokens) - 4))} for key, tokens in texts.items()}
    near = []
    for left, right in itertools.combinations(records, 2):
        a, b = shingles[left['id']], shingles[right['id']]
        score = len(a & b) / len(a | b) if a | b else 0
        if score >= 0.45 and left['content_hash'] != right['content_hash']:
            near.append({'skill_ids': [left['id'], right['id']], 'five_token_jaccard': round(score, 4),
                         'recommendation': 'potential_duplicate_pending_review',
                         'note': 'Lexical candidate, not proof of common authorship or equivalent behavior'})
    groups = []
    for key, members in hashes.items():
        if len(members) > 1:
            groups.append({'type': 'exact_content', 'key': key, 'skill_ids': members})
    for key, members in sources.items():
        if len(members) > 1:
            groups.append({'type': 'same_claimed_resource_url', 'key': key, 'skill_ids': members})
    return {'duplicate_groups': groups, 'near_identical_candidates': near,
            'shared_upstream_collections': [{'url': key, 'skill_ids': members,
                                            'note': 'Shared collection, not evidence of duplicate skills'}
                                           for key, members in sorted(upstream_groups.items()) if len(members) > 1]}


def build():
    old_records = read_json('catalog/skills.json')['skills']
    registry = {row['path']: row for row in read_json('catalog/phase-2-baseline.json')['skills']}
    registry.update({row['path']: row for row in old_records})
    records = [inspect(path, registry.get(str(path.relative_to(ROOT)))) for path in discover()]
    notes = read_json('catalog/review-notes.json')['reviews']
    known_ids = {row['id'] for row in records}
    if not set(notes) <= known_ids:
        raise ValueError('Review notes refer to unknown stable IDs')
    for row in records:
        row['human_review'] = notes.get(row['id'])
    by_slug = {Path(row['path']).parent.name: row for row in records}
    for row in records:
        row['dependencies']['subskill_references'] = [
            {'slug': slug, 'skill_id': by_slug[slug]['id'] if slug in by_slug else None,
             'status': 'present_inactive_unreviewed' if slug in by_slug else 'unresolved_skill_or_route_reference'}
            for slug in row['dependencies'].pop('subskill_mentions')]
    overlaps = read_json('catalog/overlap-reviews.json')['groups']
    for group in overlaps:
        group['skill_ids'] = [by_slug[slug]['id'] for slug in group['skill_slugs']]
        for slug in group['skill_slugs']:
            by_slug[slug]['related_skill_ids'].extend(group['skill_ids'])
    lexical = relationships(records)
    for group in lexical['duplicate_groups'] + lexical['near_identical_candidates']:
        for row in records:
            if row['id'] in group['skill_ids']:
                row['related_skill_ids'].extend(group['skill_ids'])
    for row in records:
        row['related_skill_ids'] = sorted(set(row['related_skill_ids']) - {row['id']})
    source_records = [
        {'id': 'source-michael-saruggia-skills', 'name': 'Michael Saruggia skills page (user-provided label)',
         'url': 'https://michaelsaruggia.com/skills', 'source_type': 'aggregator_candidate',
         'review_status': 'external_access_pending', 'access_status': 'Prior Phase 1 proxy 403; not retried in Phase 2',
         'creator_verified': False, 'license': None, 'skill_ids': [],
         'notes_path': 'skills-library/sources/michael-saruggia.md'},
        {'id': 'source-coldiq-claimed', 'name': 'ColdIQ (as declared in imported metadata)', 'url': 'https://coldiq.com/skills',
         'source_type': 'claimed_aggregator', 'review_status': 'local_metadata_only', 'creator_verified': False,
         'license': None, 'skill_ids': [r['id'] for r in records if r['source_id'] == 'source-coldiq-claimed'],
         'note': 'Creator and install target vary per record. Aggregator attribution does not establish upstream authorship or rights.'},
        {'id': 'source-unattributed-imports', 'name': 'Imported instructions with unverified original provenance', 'url': None,
         'source_type': 'unresolved_provenance', 'review_status': 'needs_review', 'creator_verified': False,
         'license': None, 'skill_ids': [r['id'] for r in records if r['source_id'] == 'source-unattributed-imports'],
         'note': 'Body links and provider names are not treated as author/source evidence. Original import paths remain in the baseline.'},
    ]
    upstream_urls = sorted({row['upstream_candidate_url'] for row in records if row['upstream_candidate_url']})
    for url in upstream_urls:
        source_records.append({'id': 'upstream-' + hashlib.sha256(url.lower().encode()).hexdigest()[:12],
                               'name': url.removeprefix('https://github.com/'), 'url': url,
                               'source_type': 'install_target_candidate', 'review_status': 'unverified_not_fetched',
                               'creator_verified': False, 'license': None,
                               'skill_ids': [r['id'] for r in records if r['upstream_candidate_url'] == url],
                               'note': 'Parsed from an install instruction; availability, authenticity, file path, and license remain unverified.'})
    metrics = {
        'skills': len(records), 'categories': len({r['category'] for r in records}),
        'category_counts': dict(sorted(Counter(r['category'] for r in records).items())),
        'quality_counts': dict(sorted(Counter(r['quality_classification'] for r in records).items())),
        'frontmatter_counts': dict(sorted(Counter(r['frontmatter']['status'] for r in records).items())),
        'compatibility_counts': dict(sorted(Counter(r['codex_cloud_compatibility']['assessment'] for r in records).items())),
        'package_counts': dict(sorted(Counter(r['package_completeness'] for r in records).items())),
        'skills_with_service_mentions': sum(bool(r['dependencies']['service_mentions']) for r in records),
        'skills_with_missing_companions': sum(any(ref['status'] == 'missing_companion' for ref in r['dependencies']['local_references']) for r in records),
        'skills_with_unresolved_external_paths': sum(any(ref['status'] == 'external_or_placeholder_path' for ref in r['dependencies']['local_references']) for r in records),
        'missing_companion_references': sum(sum(ref['status'] == 'missing_companion' for ref in r['dependencies']['local_references']) for r in records),
        'unknown_creators': sum(r['creator'] is None for r in records),
        'unknown_source_urls': sum(r['original_source_url'] is None for r in records),
        'inactive': sum(r['activation_status'] == 'inactive' for r in records),
    }
    table = '# Searchable skill index\n\nGenerated by `python3 scripts/catalog.py generate`. All records are inactive; classifications are static assessments, not execution approvals.\n\n| Skill | Category | Quality | Codex assessment | Stable ID |\n| --- | --- | --- | --- | --- |\n'
    for row in records:
        table += f"| [{row['name'].replace('|', '/')}](../{row['path']}) | {row['category']} | {row['quality_classification']} | {row['codex_cloud_compatibility']['assessment']} | `{row['id']}` |\n"
    return {
        'catalog/skills.json': encoded({'schema_version': SCHEMA, 'skills': records}),
        'catalog/sources.json': encoded({'schema_version': SCHEMA, 'sources': source_records}),
        'catalog/analysis.json': encoded({'schema_version': SCHEMA, 'metrics': metrics, **lexical, 'functional_overlaps': overlaps}),
        'catalog/index.md': table,
    }


def preservation_errors(records):
    baseline = read_json('catalog/phase-2-baseline.json')
    migrations = read_json('catalog/path-migrations.json')['migrations']
    mapping = {row['old_path']: row['new_path'] for row in migrations}
    by_id = {row['id']: row for row in records}
    errors = []
    if len(mapping) != len(migrations) or len(set(mapping.values())) != len(migrations):
        errors.append('Migration paths are not unique')
    for before in baseline['skills']:
        after = by_id.get(before['id'])
        if not after:
            errors.append('Lost baseline skill: ' + before['original_path'])
            continue
        expected_path = mapping.get(before['original_path'], before['original_path'])
        if after['path'] != expected_path:
            errors.append('Baseline migration mismatch: ' + before['original_path'])
        if before['sha256'] != after['content_hash']['value'] or before['size_bytes'] != after['size_bytes']:
            errors.append('Original source bytes changed: ' + before['original_path'])
        result = subprocess.run(['git', 'show', baseline['baseline_commit'] + ':' + before['original_path']],
                                cwd=ROOT, capture_output=True)
        if result.returncode or hashlib.sha256(result.stdout).hexdigest() != before['sha256']:
            errors.append('Baseline does not match historical Git content: ' + before['original_path'])
    return errors


def credential_findings():
    """Limited pattern scan, never prints matched values. Not a proof of absence."""
    patterns = [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                r'\bgh[pousr]_[A-Za-z0-9]{30,}\b', r'\bgithub_pat_[A-Za-z0-9_]{30,}\b',
                r'\bAKIA[0-9A-Z]{16}\b', r'\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{30,}\b',
                r'(?i)(?:api[_-]?key|api[_-]?secret|access[_-]?token|client[_-]?secret)\s*[:=]\s*[\x22\x27]?[A-Za-z0-9_-]{32,}']
    findings = []
    for path in ROOT.rglob('*'):
        if not path.is_file() or any(part in ('.git', '__pycache__') for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix == '.py':
            # Scan Python too; the regular expressions themselves don't contain actual matching values.
            pass
        for n, line in enumerate(path.read_text(errors='replace').splitlines(), 1):
            if any(re.search(pattern, line) for pattern in patterns):
                findings.append({'path': str(path.relative_to(ROOT)), 'line': n})
    return findings


def validate():
    errors = []
    for path in ROOT.rglob('*.json'):
        if '.git' in path.relative_to(ROOT).parts:
            continue
        try:
            json.loads(path.read_text())
        except (ValueError, UnicodeError) as exc:
            errors.append('Invalid JSON: ' + str(path.relative_to(ROOT)) + ': ' + str(exc))
    if errors:
        return errors
    rows = read_json('catalog/skills.json')['skills']
    ids, paths = [r['id'] for r in rows], [r['path'] for r in rows]
    if len(ids) != len(set(ids)):
        errors.append('Duplicate stable IDs')
    if len(paths) != len(set(paths)):
        errors.append('Duplicate catalog paths')
    if set(paths) != {str(p.relative_to(ROOT)) for p in discover()}:
        errors.append('Filesystem/catalog coverage mismatch')
    source_ids = {s['id'] for s in read_json('catalog/sources.json')['sources']}
    for row in rows:
        path = ROOT / row['path']
        parts = Path(row['path']).parts
        if len(parts) != 4 or parts[0] != 'skills-library' or parts[-1] != 'SKILL.md' or not all(SLUG.fullmatch(p) for p in parts[1:3]):
            errors.append('Noncanonical path: ' + row['path'])
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != row['content_hash']['value']:
            errors.append('Missing path or incorrect hash: ' + row['path'])
        if not set(row['related_skill_ids']) <= set(ids) - {row['id']}:
            errors.append('Unresolved/self-related ID: ' + row['id'])
        if row['source_id'] not in source_ids:
            errors.append('Unresolved source ID: ' + row['id'])
        if row['quality_classification'] not in QUALITY or row['codex_cloud_compatibility']['assessment'] not in COMPATIBILITY:
            errors.append('Invalid classification: ' + row['id'])
        if row['activation_status'] != 'inactive' or row['activation_approval'] is not None:
            errors.append('Imported record activated: ' + row['id'])
    errors.extend(preservation_errors(rows))
    for source in read_json('catalog/sources.json')['sources']:
        if not set(source['skill_ids']) <= set(ids):
            errors.append('Source contains unresolved skill IDs: ' + source['id'])
    for path in ROOT.rglob('*'):
        if '.git' in path.relative_to(ROOT).parts:
            continue
        if path.is_file() and path.name.lower().startswith('skill.md'):
            if is_native_workflow(ROOT, path):
                continue
            if path.name != 'SKILL.md' or path.relative_to(ROOT).parts.count('skills-library') != 1:
                errors.append('Malformed skill filename or duplicate prefix: ' + str(path.relative_to(ROOT)))
        if path.is_dir() and path.relative_to(ROOT).parts.count('skills-library') > 1:
            errors.append('Duplicated library directory prefix: ' + str(path.relative_to(ROOT)))
    errors.extend(native_skill_errors(ROOT))
    findings = credential_findings()
    if findings:
        errors.append('Credential-like patterns (values redacted): ' + json.dumps(findings))
    for path, expected in build().items():
        if not (ROOT / path).exists() or (ROOT / path).read_text() != expected:
            errors.append('Generated output out of date: ' + path)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['generate', 'validate', 'search'])
    parser.add_argument('query', nargs='?', default='')
    args = parser.parse_args()
    if args.command == 'generate':
        for path, content in build().items():
            (ROOT / path).write_text(content)
        print('Generated skills, sources, analysis, and searchable Markdown index; original skills unchanged.')
    elif args.command == 'validate':
        errors = validate()
        if errors:
            print('\n'.join('FAIL: ' + error for error in errors))
            return 1
        print('PASS: JSON, coverage, paths, IDs, hashes, relationships, sources, inactive area, preservation against Git baseline, generated-output synchronization, and limited credential-pattern scan.')
        print('Runtime, external availability, licensing, and exhaustive secret detection NOT validated.')
    else:
        for row in read_json('catalog/skills.json')['skills']:
            if args.query.casefold() in json.dumps(row, ensure_ascii=False).casefold():
                print(f"{row['id']} | {row['name']} | {row['path']} | {row['quality_classification']} | inactive")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError) as error:
        print('FAIL:', error, file=sys.stderr)
        sys.exit(1)
