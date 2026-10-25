"""Versioned historical audit; never authorizes skill use or changes evidence."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def sha(data):return hashlib.sha256(data).hexdigest()


def safe(root,relative):
    if not isinstance(relative,str) or not relative or Path(relative).is_absolute() or '..' in Path(relative).parts:
        raise ValueError('Unsafe historical path')
    path=Path(root)/relative
    if any(p.is_symlink() for p in (path,*path.parents)) or not path.resolve().is_relative_to(Path(root).resolve()):
        raise ValueError('Unsafe historical path')
    return path


def validate(root,profile='functional-v1',*,object_root=None):
    """Audit copies may use the original read-only object store. No execution grant."""
    root=Path(root).resolve();objects=Path(object_root or root).resolve()
    result={'profile':profile,'status':'FAIL','historical_reproducibility':{'status':'BLOCKED'},
            'current_compatibility':{'status':'BLOCKED'},'authorization':'Historical audit only; no current skill permission.'}
    try:
        registry=json.loads(safe(root,'hub/historical-evidence.json').read_text())
        if not isinstance(registry,dict) or registry.get('schema_version')!=1 or not isinstance(registry.get('profiles'),dict):raise ValueError('Invalid history profile schema')
        spec=registry['profiles'].get(profile)
        if not isinstance(spec,dict):raise ValueError('Unknown history profile')
        for field in ('evidence_directory','metadata_path','checker_path'):
            safe(root,spec.get(field))
        if not isinstance(spec.get('checker_sha256'),str) or not re.fullmatch('[0-9a-f]{64}',spec['checker_sha256']):
            raise ValueError('Invalid historical checker hash')
        for key in ('evidence_ref','snapshot_ref'):
            ref=spec.get(key)
            if not isinstance(ref,str) or not re.fullmatch('[0-9a-f]{40}',ref):raise ValueError('History requires exact Git commit IDs')
            probe=subprocess.run(['git','cat-file','-t',ref],cwd=objects,capture_output=True,text=True)
            if probe.returncode or probe.stdout.strip()!='commit':
                result.update(status='BLOCKED',reason='Missing pinned Git commit: '+ref);return result
        def historical(ref,path):
            safe(root,path)
            p=subprocess.run(['git','show',ref+':'+path],cwd=objects,capture_output=True)
            if p.returncode:raise ValueError('Pinned historical file unavailable: '+path)
            return p.stdout
        evidence=spec.get('evidence_files')
        if not isinstance(evidence,dict) or not evidence or any(not isinstance(k,str) or not isinstance(v,str) or not re.fullmatch('[0-9a-f]{64}',v) for k,v in evidence.items()):raise ValueError('Invalid historical inventory')
        prefix=spec['evidence_directory'].rstrip('/')+'/'
        actual={str(p.relative_to(root)) for p in safe(root,spec['evidence_directory']).rglob('*') if p.is_file()}
        if actual!=set(evidence):raise ValueError('Historical inventory coverage drift')
        saved={}
        for path,digest in evidence.items():
            if not path.startswith(prefix):raise ValueError('Evidence outside registered directory')
            data=safe(root,path).read_bytes()
            if sha(data)!=digest or sha(historical(spec['evidence_ref'],path))!=digest:raise ValueError('Historical evidence drift: '+path)
            saved[path]=data
        meta=json.loads(saved[spec['metadata_path']]);checker=spec['checker_path']
        if not isinstance(meta,dict) or not isinstance(meta.get('protected_hashes'),dict):raise ValueError('Invalid original metadata schema')
        if checker not in saved or spec['checker_sha256']!=sha(saved[checker]):raise ValueError('Historical checker drift')
        if meta.get('starting_commit')!=spec['snapshot_ref']:raise ValueError('Historical provenance mismatch')
        protected=meta['protected_hashes'];drift=[];source_drift=[];snapshot={}
        for path,digest in protected.items():
            data=historical(spec['snapshot_ref'],path)
            if sha(data)!=digest:raise ValueError('Original source/policy hash mismatch: '+path)
            snapshot[path]=data
            current=safe(root,path)
            if not current.is_file() or sha(current.read_bytes())!=digest:
                drift.append(path)
                if path.startswith(('skills-library/','catalog/','.agents/')):source_drift.append(path)
        overlay='hub/skill-use-reviews.json';data=safe(root,overlay).read_bytes()
        if sha(data)!=meta['review_overlay_sha256']:raise ValueError('Standing approval overlay drift')
        snapshot[overlay]=data
        with tempfile.TemporaryDirectory(prefix='hub-history-') as temp:
            target=Path(temp)
            for path,data in {**saved,**snapshot}.items():
                p=safe(target,path);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
            proc=subprocess.run([sys.executable,'-B',str(target/checker)],cwd=target,capture_output=True,text=True,timeout=30)
        result['historical_reproducibility']={'status':'PASS' if proc.returncode==0 else 'FAIL','checker_exit_code':proc.returncode,
             'result':json.loads(proc.stdout) if proc.returncode==0 else None,'stderr':proc.stderr,
             'evidence_files':len(evidence),'protected_snapshot_files':len(protected),
             'evidence_ref':spec['evidence_ref'],'snapshot_ref':spec['snapshot_ref']}
        result['current_compatibility']={'status':'FAIL' if source_drift else 'PARTIAL' if drift else 'PASS',
             'changed_historical_pins':drift,'source_integrity_failures':source_drift,
             'meaning':'Historical success does not certify current software. Run current unit and evidence suites separately.'}
        result['status']='FAIL' if proc.returncode or source_drift else 'PARTIAL' if drift else 'PASS'
    except (ValueError,KeyError,TypeError,OSError,subprocess.TimeoutExpired) as error:
        result.update(status='FAIL',reason=str(error))
    return result
