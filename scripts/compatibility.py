#!/usr/bin/env python3
"""Review Phase 5/7.5 historical reproducibility and current behavior separately."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hub.compatibility import validate

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current-only', action='store_true', help='Skip exact-snapshot reproduction; never reports a historical PASS.')
    args = parser.parse_args()
    result = validate(Path(__file__).resolve().parents[1], reproduce=not args.current_only)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['status'] in ('PASS', 'CURRENT_ONLY') else 1)
