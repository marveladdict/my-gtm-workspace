"""Keep raw historical pin checks separate from exact-base and current evidence."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hub.workbench import Workbench

HERE = Path(__file__).resolve().parent


def run():
    w = Workbench(ROOT)
    current = {}
    for label, project in [('signalharbor', 'p-6ce38cfb7e0e41228a4e7b4086bfac6c'),
                           ('harbormint', 'p-0200dbf56b154f6d8319a4a62835baad')]:
        current[label] = w.validate(project)
        assert current[label]['status'] == current[label]['workflow']['status'] == 'PASS'
        assert current[label]['workflow']['applications'] == 7
    base = json.loads((HERE / 'baseline.json').read_text())['base_commit']
    archive = subprocess.check_output(['git', 'archive', base], cwd=ROOT)
    git_dir = subprocess.check_output(['git', 'rev-parse', '--absolute-git-dir'], cwd=ROOT, text=True).strip()
    exact = []
    with tempfile.TemporaryDirectory(prefix='phase8-exact-base-', dir=ROOT / 'work') as temp:
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            source.extractall(temp, filter='data')
        env = dict(os.environ, GIT_DIR=git_dir, GIT_WORK_TREE=temp)
        for name, path in [('phase6', 'validation/phase-6-scale/scripts/check_evidence.py'),
                           ('phase7', 'validation/phase-7-workbench/check_evidence.py')]:
            result = subprocess.run([sys.executable, '-B', path], cwd=temp, env=env, capture_output=True)
            (HERE / 'checks' / (name + '-exact-base.stdout')).write_bytes(result.stdout)
            (HERE / 'checks' / (name + '-exact-base.stderr')).write_bytes(result.stderr)
            exact.append({'name': name, 'exact_commit': base, 'argv': [sys.executable, '-B', path],
                          'exit_code': result.returncode,
                          'meaning': 'Original checker in exact merged Phase 7.6 Git snapshot, not a current-checkout raw PASS.'})
    assert all(r['exit_code'] == 0 for r in exact), exact
    return {'status': 'PASS', 'current_saved_project_validation': current,
            'exact_base_reproduction': exact,
            'limits': 'No historical pins changed. Current raw Phase 6/7 reject the intentional AGENTS.md guide link. Phase 7.6 raw final checker still requires an unavailable local-only Git object.'}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
