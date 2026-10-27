#!/usr/bin/env python3
"""Preserve the original Phase 7.5 checker; reproduce its pinned software.

An audit-only temporary directory is not a working checkout/worktree and grants
no skill application. The real current project is checked separately.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
BASE='4124294954af240772fc0147343f69fa17e7166e'
sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench

def check():
    pins=json.loads((ROOT/'validation/phase-7-6-usability/baseline.json').read_text())
    assert pins['base_commit']==BASE
    changed=[p for p,h in pins['protected_files'].items()
             if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    assert not changed, 'Prior evidence/import/policy drift: '+str(changed)
    entries=subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=ROOT).split(b'\0')
    blobs=[]
    for item in entries:
        if not item:continue
        meta,path=item.split(b'\t',1);mode,kind,sha=meta.split();name=path.decode()
        assert kind==b'blob' and mode in {b'100644',b'100755'}
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        blobs.append((sha.decode(),name))
    proc=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(s for s,_ in blobs)+'\n').encode(),cwd=ROOT,capture_output=True,check=True)
    data=proc.stdout;offset=0
    with tempfile.TemporaryDirectory(prefix='phase75-audit-') as temporary:
        audit=Path(temporary)
        for sha,name in blobs:
            end=data.index(b'\n',offset);header=data[offset:end].split();size=int(header[2]);offset=end+1
            content=data[offset:offset+size];offset+=size+1
            assert hashlib.sha1(b'blob '+str(size).encode()+b'\0'+content).hexdigest()==sha
            path=audit/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(content)
        gitdir=subprocess.check_output(['git','rev-parse','--absolute-git-dir'],cwd=ROOT,text=True).strip()
        env=dict(os.environ,GIT_DIR=gitdir,GIT_WORK_TREE=str(audit))
        original=subprocess.run([sys.executable,'-B','validation/phase-7-5-hands-on/check_evidence.py'],cwd=audit,env=env,capture_output=True,text=True,timeout=60)
    w=Workbench(ROOT);project='p-6ce38cfb7e0e41228a4e7b4086bfac6c'
    current=w.validate(project)
    return {'status':'PASS' if original.returncode==0 and current['status']=='PASS' else 'FAIL',
            'pinned_commit':BASE,'historical_reproducibility':{'exit_code':original.returncode,
                'result':json.loads(original.stdout) if original.returncode==0 else None,'stderr':original.stderr},
            'current_project_compatibility':current,'prior_protected_files_unchanged':len(pins['protected_files']),
            'direct_original_checker':'Current-tree FAIL is expected: its unchanged historical Hub-code pins differ from this engineering phase. It is not reported as a current PASS.',
            'notice':'No historical outcome, checker, source, approval or project was rewritten. Pinned-code reproducibility and current-project compatibility are different claims.'}

if __name__=='__main__':
    result=check();print(json.dumps(result,indent=2));raise SystemExit(result['status']!='PASS')
