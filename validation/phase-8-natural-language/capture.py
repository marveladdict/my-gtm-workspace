"""Capture genuine Workbench CLI calls; no reasoning, grants or simulated replies."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.label.replace('-', '').isalnum() or not args.arguments:
        parser.error('Use an alphanumeric label and real Workbench arguments.')
    logs = HERE / 'pilot' / 'commands'
    logs.mkdir(parents=True, exist_ok=True)
    target = logs / args.label
    if target.with_suffix('.stdout').exists():
        parser.error('Capture labels are append-only; choose a new label.')
    argv = [sys.executable, '-B', 'scripts/workbench.py', '--json', *args.arguments]
    started = datetime.now(timezone.utc).isoformat()
    result = subprocess.run(argv, cwd=ROOT, capture_output=True)
    stdout = target.with_suffix('.stdout')
    stderr = target.with_suffix('.stderr')
    stdout.write_bytes(result.stdout)
    stderr.write_bytes(result.stderr)
    receipt = {'argv': argv, 'started_at': started, 'returncode': result.returncode,
               'stdout': str(stdout.relative_to(HERE)), 'stderr': str(stderr.relative_to(HERE)),
               'stdout_sha256': hashlib.sha256(result.stdout).hexdigest(),
               'stderr_sha256': hashlib.sha256(result.stderr).hexdigest()}
    with (HERE / 'pilot' / 'commands.jsonl').open('a') as stream:
        stream.write(json.dumps(receipt) + '\n')
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
