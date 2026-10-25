#!/usr/bin/env python3
"""Read-only version-aware historical validation entry point."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hub.history import validate
if __name__=='__main__':
 result=validate(Path(__file__).resolve().parents[1]);print(json.dumps(result,indent=2))
 sys.exit(2 if result['status']=='BLOCKED' else 1 if result['status']=='FAIL' else 0)
