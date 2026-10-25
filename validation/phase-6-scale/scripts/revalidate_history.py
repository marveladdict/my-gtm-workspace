#!/usr/bin/env python3
"""Run the untouched old checker against its own exact historical snapshot.

Does not weaken any assertion or overwrite historical evidence. Only mismatched
protected code/policy files are restored in a temporary test fixture, with exact
recorded hashes. Current-tree integrity is separately checked against Phase 6.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'validation/phase-6-scale'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    old=ROOT/'validation/functional-tests';meta=json.loads((old/'run-metadata.json').read_text())
    changes=[]
    with tempfile.TemporaryDirectory(prefix='phase6-historical-') as tmp:
        root=Path(tmp);evidence=root/'validation/functional-tests'
        shutil.copytree(old,evidence)
        for relative,expected in meta['protected_hashes'].items():
            source=ROOT/relative;target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
            if sha(source)==expected:shutil.copyfile(source,target)
            else:
                proc=subprocess.run(['git','show',meta['starting_commit']+':'+relative],cwd=ROOT,capture_output=True,check=True)
                assert hashlib.sha256(proc.stdout).hexdigest()==expected,relative
                target.write_bytes(proc.stdout)
                changes.append({'path':relative,'historical_sha256':expected,'current_sha256':sha(source),
                                'historical_ref':meta['starting_commit']})
        overlay=root/'hub/skill-use-reviews.json';shutil.copyfile(ROOT/'hub/skill-use-reviews.json',overlay)
        assert sha(overlay)==meta['review_overlay_sha256']
        proc=subprocess.run([sys.executable,'-B',str(evidence/'check_evidence.py')],cwd=root,capture_output=True,text=True)
        result={'scope':'Historical snapshot validation, not claim old checker passes against changed current code/policy.',
                'returncode':proc.returncode,'restored_hash_matched_files':changes,'stdout':proc.stdout,'stderr':proc.stderr}
        (BASE/'reports/historical-functional-revalidation.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({'returncode':proc.returncode,'restored_files':[c['path'] for c in changes],
                          'result':json.loads(proc.stdout) if proc.returncode==0 else proc.stderr},indent=2))
        return proc.returncode


if __name__=='__main__':sys.exit(main())
