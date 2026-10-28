"""Read-only, version-aware review of the two Phase 7.6 historical failures.

Original checkers and evidence are never rewritten or projected to fictitious
hashes. Exact snapshot reproduction, declared provenance evolution and current
software behavior are separate results. Nothing here grants instruction authority.
"""
from functools import partial
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

from .engine import Hub
from .history import safe
from .multi_skill import digest, prepare, retrieval_snapshot
from .skill_use import document_hash, require_run_capability
from .workbench import Workbench

CHECKERS = {'phase5': 'experiments/phase-5-multi-skill/validation/check_evidence.py',
            'phase75': 'validation/phase-7-5-hands-on/check_evidence.py'}
PROFILE = 'hub/compatibility-profiles.json'
REGISTRY = 'hub/workflow-authorizations.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, path):
    return json.loads(safe(root, path).read_text())


def git(root, *args):
    p = subprocess.run(['git', *args], cwd=root, capture_output=True, timeout=60)
    require(p.returncode == 0, 'Pinned Git data unavailable: ' + p.stderr.decode(errors='replace')[:300])
    return p.stdout


def profile(root):
    data = read(root, PROFILE)
    require(data.get('schema_version') == 1, 'Unsupported compatibility profile.')
    require(re.fullmatch('[0-9a-f]{40}', data.get('historical_commit', '')) is not None,
            'An exact historical commit is required.')
    require(set(data['checker_sha256']) == set(CHECKERS), 'Unexpected historical checker set.')
    for name, path in CHECKERS.items():
        require(digest(safe(root, path)) == data['checker_sha256'][name], 'Historical checker changed: ' + name)
    return data


def inventory(root, spec, *, object_root=None):
    """Exact evidence inventory, derived from pinned Git objects, including coverage."""
    objects = Path(object_root or root).resolve()
    ref = spec['historical_commit']
    paths = git(objects, 'ls-tree', '-r', '--name-only', ref, '--', *spec['evidence_roots']).decode().splitlines()
    require(bool(paths), 'Empty historical inventory.')
    actual = set()
    for relative in spec['evidence_roots']:
        area = safe(root, relative)
        for p in area.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc':
                safe(root, str(p.relative_to(root)))
                actual.add(str(p.relative_to(root)))
    require(actual == set(paths), 'Historical evidence coverage changed.')
    # One Git archive avoids hundreds of Git processes; data-filter extraction is
    # unnecessary because only regular member bytes are read, never executed.
    raw = git(objects, 'archive', ref, '--', *spec['evidence_roots'])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for name in paths:
            member = archive.getmember(name)
            require(member.isfile(), 'Historical evidence is not a regular file: ' + name)
            expected = archive.extractfile(member).read()
            require(safe(root, name).read_bytes() == expected, 'Historical evidence changed: ' + name)
    return {'status': 'PASS', 'files_byte_identical': len(paths), 'reference': ref}


def provenance(root, spec, *, object_root=None):
    """Keep original pins intact; permit only the exact explicitly reviewed deltas."""
    objects = Path(object_root or root).resolve()
    baseline = read(root, 'validation/phase-7-5-hands-on/baseline.json')
    declared = spec['expected_software_changes']
    observed = []
    for path, old in baseline['protected_sha256'].items():
        if path == REGISTRY:
            continue
        current = digest(safe(root, path))
        if current != old:
            require(path in declared and declared[path]['before'] == old and declared[path]['after'] == current,
                    'Unexpected protected source/software drift: ' + path)
            observed.append(path)
        else:
            require(path not in declared, 'Declared software change no longer matches: ' + path)
    require(set(observed) == set(declared), 'Software change coverage mismatch.')
    for path, expected in spec['current_dependency_sha256'].items():
        require(digest(safe(root, path)) == expected, 'Compatibility dependency drift: ' + path)
    old = json.loads(git(objects, 'show', spec['historical_commit'] + ':' + REGISTRY))
    current = read(root, REGISTRY)
    require(current['schema_version'] == old['schema_version'] == 1, 'Registry schema drift.')
    require(current['grants'][:len(old['grants'])] == old['grants'], 'Historical grant changed or removed.')
    additions = current['grants'][len(old['grants']):]
    expected = spec['expected_registry_additions']
    require(len(additions) == len(expected), 'Unexpected registry extension count.')
    for grant in additions:
        require(grant['authorization_id'] in expected and document_hash(grant) == expected[grant['authorization_id']],
                'Unreviewed registry extension or changed archived grant.')
        require(grant['state'] == 'archived' and grant['capabilities'] == ['historical_validation'],
                'Additional grant must remain archived and historical-only.')
    return {'status': 'PASS', 'classification': 'EXPECTED_VERSION_EVOLUTION',
            'changed_software': observed, 'unchanged_historical_grants': len(old['grants']),
            'exact_reviewed_archived_additions': [g['authorization_id'] for g in additions]}


def current_phase5(root, spec):
    """Run the unchanged checker with current code, not a historical code projection."""
    path = safe(root, CHECKERS['phase5'])
    module_spec = importlib.util.spec_from_file_location('original_phase5_compatibility', path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    # Explicit repository selection supports test fixtures; version/default and
    # all current code remain unchanged. No hash/fixture/assertion substitution.
    module.Hub = partial(Hub, root)
    result = module.validate()
    cases = []
    for name, status in [('third-request', 'review_required'), ('missing-information', 'needs_information'),
                         ('unavailable-service', 'blocked')]:
        base = 'experiments/phase-5-multi-skill/validation/robustness/' + name + '/'
        saved = read(root, base + 'stdout.json')
        actual = prepare(Hub(root), saved['objective'], read(root, base + 'brief.json'), read(root, base + 'design.json'))
        require(actual['status'] == saved['status'] == status, 'Current robustness status regression: ' + name)
        require(module.retrieval_only(actual) == module.retrieval_only(saved), 'Current retrieval/design regression: ' + name)
        cases.append({'case': name, 'status': status, 'semantic_snapshot': 'IDENTICAL',
                      'historical_discovery_version': saved.get('discovery_version', 1),
                      'current_discovery_version': actual.get('discovery_version', 1)})
    return {'status': 'PASS', 'classification': 'METADATA_ONLY_DRIFT', 'original_checker': result, 'cases': cases}


def current_phase75(root, spec):
    """Current validation of byte-identical historical data, independent of code pins."""
    project = read(root, 'validation/phase-7-5-hands-on/project.json')['project_id']
    w = Workbench(root)
    state = w.load(project)
    checked = w.validate(project)
    require(state['status'] == 'PARTIAL' and checked['status'] == 'PASS', 'Historical project state regression.')
    workflow = checked['workflow']
    require(workflow['status'] == 'PASS' and (workflow['applications'], workflow['handoffs'], workflow['final_contributions']) == (7, 14, 7),
            'Current historical artifact/handoff validation regression.')
    require(workflow['application_statuses']['experiment'] == 'PARTIAL', 'Historical method outcome drift.')
    require(w.status(project)['authorization']['state'] == 'ARCHIVED', 'Historical grant is no longer archived.')
    require(w.plan(project, state)['status'] == 'blocked', 'Archived grant permits current application.')
    first = next(iter(state['records'].values()))
    try:
        require_run_capability(root, first['skill_id'], state['authorization_id'], run_id=project,
                               run_dir=w.folder(project) / 'run', objective=state['objective'], brief=state['brief'], design=w.design(state))
    except PermissionError:
        denied = True
    else:
        raise ValueError('Archived historical grant authorizes new method application.')
    return {'status': 'PASS', 'classification': 'EXPECTED_VERSION_EVOLUTION', 'project': project,
            'project_status': 'PARTIAL', 'workflow': workflow, 'archived_new_application_denied': denied,
            'meaning': 'Current code validates identical old records/exports and denies new use; original software-pin assertions remain historical.'}


def historical_reproducibility(root, spec, *, object_root=None):
    objects = Path(object_root or root).resolve()
    ref = spec['historical_commit']
    # Execute only these original, pinned standard-library maintenance checkers.
    for name, path in CHECKERS.items():
        import hashlib
        require(hashlib.sha256(git(objects, 'show', ref + ':' + path)).hexdigest() == spec['checker_sha256'][name],
                'Pinned historical checker mismatch: ' + name)
    raw = git(objects, 'archive', ref)
    results = {}
    with tempfile.TemporaryDirectory(prefix='gtm-compatibility-') as temp:
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            archive.extractall(temp, filter='data')
        git_dir = git(objects, 'rev-parse', '--absolute-git-dir').decode().strip()
        env = dict(os.environ, GIT_DIR=git_dir, GIT_WORK_TREE=temp)
        for name, path in CHECKERS.items():
            p = subprocess.run([sys.executable, '-B', path], cwd=temp, env=env,
                               capture_output=True, text=True, timeout=60)
            results[name] = {'status': 'PASS' if p.returncode == 0 else 'FAIL', 'exit_code': p.returncode,
                             'result': json.loads(p.stdout) if p.returncode == 0 else None, 'stderr': p.stderr}
    return {'status': 'PASS' if all(r['status'] == 'PASS' for r in results.values()) else 'FAIL',
            'exact_commit': ref, 'checkers': results,
            'meaning': 'Original code, policy, fixtures and assertions; no current behavior or new authority inferred.'}


def validate(root, *, reproduce=True, object_root=None):
    root = Path(root).resolve()
    result = {'status': 'FAIL', 'authority': 'read_only_validation; no run or grant mutation'}
    try:
        spec = profile(root)
        result['historical_evidence'] = inventory(root, spec, object_root=object_root)
        result['provenance'] = provenance(root, spec, object_root=object_root)
        result['historical_reproducibility'] = historical_reproducibility(root, spec, object_root=object_root) if reproduce else {
            'status': 'NOT_RUN', 'meaning': 'Explicit current-only diagnostic; not a historical reproducibility pass.'}
        result['current_behavior'] = {'phase5': current_phase5(root, spec), 'phase75': current_phase75(root, spec)}
        if not reproduce:
            result['status'] = 'CURRENT_ONLY'
        else:
            result['status'] = 'PASS' if result['historical_reproducibility']['status'] == 'PASS' else 'FAIL'
        result['compatibility'] = 'EXPECTED_VERSION_EVOLUTION' if result['status'] in ('PASS', 'CURRENT_ONLY') else 'UNRESOLVED'
        result['original_phase75_direct_check'] = 'Still rejects old exact code/registry pins on current checkout; not rewritten.'
    except (ValueError, KeyError, TypeError, OSError, AssertionError, subprocess.TimeoutExpired, tarfile.TarError) as error:
        result.update(status='FAIL', reason=str(error), compatibility='UNRESOLVED')
    return result
