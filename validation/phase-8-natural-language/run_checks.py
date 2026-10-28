"""Run required original maintenance checks and retain completed subprocess output."""
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

CHECKS = [
    ('unittest', ['-m', 'unittest', 'discover', '-s', 'tests', '-v']),
    ('hub', ['scripts/hub.py', 'validate']),
    ('catalog', ['scripts/catalog.py', 'validate']),
    ('phase5', ['experiments/phase-5-multi-skill/validation/check_evidence.py']),
    ('phase6', ['validation/phase-6-scale/scripts/check_evidence.py']),
    ('phase61', ['validation/phase-6-1/scripts/check_evidence.py']),
    ('phase7', ['validation/phase-7-workbench/check_evidence.py']),
    ('phase75-raw-current', ['validation/phase-7-5-hands-on/check_evidence.py']),
    ('phase76-final', ['validation/phase-7-6-usability/final/check_evidence.py']),
    ('compatibility', ['scripts/compatibility.py']),
    ('history', ['scripts/history.py']),
]


def main():
    checks = HERE / 'checks'
    checks.mkdir(exist_ok=True)
    results = []
    for name, args in CHECKS:
        argv = [sys.executable, '-B', *args]
        started = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(argv, cwd=ROOT, capture_output=True)
        (checks / (name + '.stdout')).write_bytes(result.stdout)
        (checks / (name + '.stderr')).write_bytes(result.stderr)
        results.append({'name': name, 'argv': argv, 'started_at': started,
                        'exit_code': result.returncode})
        print(name + ': exit ' + str(result.returncode), flush=True)
    (checks / 'results.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
