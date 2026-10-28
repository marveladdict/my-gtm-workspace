"""Check Phase 7.6 sources, real blocked CLI run and labeled software fixtures."""
import gzip,hashlib,json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench
from hub.multi_skill import digest
BASE=Path(__file__).parent

def check():
 baseline=json.loads((BASE/'baseline.json').read_text())
 for p,h in baseline['protected_sha256'].items():
  assert digest(ROOT/p)==h,p
 assert digest(BASE/'discovery-cases.json')==baseline['discovery_fixture_sha256']
 w=Workbench(ROOT);project=json.loads((BASE/'project.json').read_text())['project_id'];s=w.load(project)
 assert not s['records'] and not s['started'] and s['authorization_id'] is None and s['final'] is None
 assert len(s['steps'])==7 and w.status(project)['status']=='AWAITING_AUTHORIZATION'
 packet=json.loads((BASE/'approval-request.json').read_text())
 assert packet==json.loads((w.folder(project)/s['approval_ref']).read_text())
 assert packet['kind']=='approval_request_not_authority'
 for r in packet['skills']:assert digest(ROOT/r['path'])==r['source_sha256']
 calls=[json.loads(row) for row in gzip.decompress((BASE/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 assert len(calls)==7 and all(c['returncode']==0 for c in calls)
 assert not any('begin' in c['argv'] or 'record' in c['argv'] or 'authorize' in c['argv'] for c in calls)
 f=json.loads((BASE/'checkpoint-correction-fixture.json').read_text())
 assert f['original_sha256_before']==f['original_sha256_after']==f['correction']['source_sha256']
 assert f['response']['response']['text']=='  Fixture choice A.\n'
 assert f['response']['response']['request_sha256']==f['pending']['request_sha256']
 checks=json.loads((BASE/'checks/results.json').read_text())
 assert {r['name'] for r in checks if r['exit_code']}=={'phase5','phase75'}
 assert all(r['exit_code']==0 for r in json.loads((BASE/'checks/pinned-results.json').read_text()))
 assert 'Ran 236 tests' in (BASE/'checks/unittest.stderr').read_text()
 return {'status':'PASS','engineering_regression_status':'PARTIAL; two immutable historical current-code checks reject new code/retrieval pins','unchanged_imported_skills':len(w.hub.rows),'demonstration':'AWAITING_AUTHORIZATION; zero applications','actual_cli_calls':len(calls),'source_preservation':'PASS','fixture_scope':'Software only; no actual approval or GTM output implied'}
if __name__=='__main__':print(json.dumps(check(),indent=2))
