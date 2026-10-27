"""Original Workbench metadata and presentation; no model, selector or grant issuer.

Owner responses and evidence declarations are operator-transcribed assertions,
not authenticated identities or factual verification. Authority stays in skill_use.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from .multi_skill import local_file, digest, ordered

COPY_HASH = 'a08cb058a8d4734dd2df33c9d6c123d9bed08817c31960e7bbe41c7d237bc91a'
COPY_CHECKPOINTS = [
    {'id': 'direction', 'label': 'Campaign direction'},
    {'id': 'subject-opening', 'label': 'Subject line and opening sentence'},
    {'id': 'body', 'label': 'Email body structure'},
]


def content(value, name, maximum=12000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(
            ord(c) < 32 and c not in '\n\t' for c in value):
        raise ValueError(f'{name} needs nonempty text, at most {maximum} characters, without control codes.')
    return value.strip()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,79}', value):
        raise ValueError('Invalid metadata ID.')
    return value


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n').encode()


def reference(w, state, name, data):
    return {'path': w.ref(state, name), 'sha256': hashlib.sha256(data).hexdigest()}


def normalize_step(w, spec):
    required = {'id', 'skill', 'reason', 'depends_on', 'requires', 'expects', 'handoff_contract'}
    if not isinstance(spec, dict) or not required <= spec.keys() or set(spec)-required-{'checkpoints'}:
        raise ValueError('A draft step needs only the documented design fields; approvals are not accepted.')
    spec = deepcopy(spec)
    identifier(spec['id'])
    for key in ('skill', 'reason', 'expects', 'handoff_contract'):
        content(spec[key], key, 4000)
    if not isinstance(spec['requires'], list) or not all(isinstance(k, str) and re.fullmatch(r'[a-z][a-z0-9_]{0,63}', k) for k in spec['requires']):
        raise ValueError('Required inputs must be simple brief keys.')
    row = w.hub.by_slug.get(spec['skill']) or w.hub.by_id.get(spec['skill'])
    if row is None:
        raise ValueError('Unknown skill in draft.')
    mandatory = COPY_CHECKPOINTS if Path(row['path']).parent.name == 'campaign-copywriting' and row['content_hash']['value'] == COPY_HASH else []
    gates = spec.setdefault('checkpoints', deepcopy(mandatory))
    if not isinstance(gates, list) or len(gates) > 20 or any(
            not isinstance(g, dict) or set(g) != {'id','label'} for g in gates):
        raise ValueError('Checkpoints need distinct id/label pairs, not approvals.')
    ids=[]
    for gate in gates:
        ids.append(identifier(gate['id']))
        content(gate['label'], 'Checkpoint label', 300)
    if len(ids) != len(set(ids)) or (mandatory and gates[:3] != mandatory):
        raise ValueError('Preserve the three original Campaign Copywriting checkpoints in order.')
    return spec


def setup(w, project, draft):
    """One atomic, reviewable design edit; existing discovery validates selection."""
    if not isinstance(draft, dict) or set(draft)-{'schema_version','kind','queries','steps','evidence'} or draft.get('schema_version') != 1 or draft.get('kind') != 'workflow_draft_not_authority':
        raise ValueError('Use a schema-1 workflow_draft_not_authority; no approval, state or grant fields.')
    folder=w.folder(project)
    with w.locked(folder):
        state=w.load(project); w.editable(state)
        if state.get('guidance_version') != 1:
            raise ValueError('Legacy design identity is preserved. Start a fresh project for guided setup.')
        steps=[normalize_step(w,s) for s in draft.get('steps', [])]
        ordered(steps)
        queries=draft.get('queries', [])
        if not isinstance(queries,list) or len(queries)>20:
            raise ValueError('Use at most 20 discovery queries.')
        for query in queries: content(query,'Query',2000)
        evidence=draft.get('evidence',{})
        if not isinstance(evidence,dict) or len(evidence)>20:raise ValueError('Evidence declarations must be a small object.')
        for key, value in evidence.items():
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,63}',key) or not isinstance(value,dict) or set(value)!={'status','note'} or value['status'] not in {'UNKNOWN','MISSING','SUPPLIED_UNVERIFIED','NOT_APPLICABLE'}:
                raise ValueError('Evidence is explicit operator metadata: status and note; never verified facts.')
            content(value['note'],'Evidence note',2000)
        state.update(steps=steps,queries=queries,authorization_id=None)
        state['brief']['evidence_declarations']=deepcopy(evidence)
        plan=w.plan(project,state)
        state.update(status=w.derive(state,plan),plan_ref=w.ref(state,'plan.json'))
        w.commit(folder,state,'guided_setup',{'plan.json':encode(plan),'workflow-draft.json':encode(draft)})
    return overview(w,project)


def latest_checkpoints(state):
    return {(entry['step'],entry['checkpoint']):entry for entry in state.get('checkpoint_log',[])}


def pending_checkpoints(state):
    latest=latest_checkpoints(state); pending=[]
    for spec in state['steps']:
        if spec['id'] in state['records']:continue
        for gate in spec.get('checkpoints',[]):
            entry=latest.get((spec['id'],gate['id']))
            if not entry or entry.get('decision') != 'approved':
                pending.append({'step':spec['id'],'checkpoint':gate['id'],'label':gate['label'],
                    'status':('REJECTED' if entry and entry.get('decision')=='rejected' else 'AWAITING_OWNER' if entry else 'REQUEST_NOT_RECORDED'),
                    'request':entry['request'] if entry else None,
                    'method_started':spec['id'] in state['started']})
                break
    return pending


def request_checkpoint(w,project,step,checkpoint,request,by,retry=False):
    folder=w.folder(project)
    with w.locked(folder):
        state=w.load(project); spec,_=w.authorized_step(project,state,step)
        if step not in state['started'] or step in state['records']:
            raise ValueError('Begin an unfinished method before requesting its confirmation.')
        pending=next((p for p in pending_checkpoints(state) if p['step']==step),None)
        if not pending or pending['checkpoint']!=checkpoint:raise ValueError('Checkpoint identity/order mismatch.')
        prior=latest_checkpoints(state).get((step,checkpoint))
        if prior and not (retry and prior.get('decision')=='rejected'):
            raise ValueError('Checkpoint already requested; preserve its evidence. Only a rejected question may explicitly retry.')
        value={'project_id':project,'step':step,'checkpoint':identifier(checkpoint),'label':pending['label'],
               'source_sha256':spec['source_sha256'],'request':content(request,'Decision request'),
               'by':content(by,'Attribution',300),'created_at':datetime.now(timezone.utc).isoformat()}
        data=encode(value);ref=reference(w,state,'checkpoint-request.json',data)
        state.setdefault('checkpoint_log',[]).append({'step':step,'checkpoint':checkpoint,'request':ref})
        w.commit(folder,state,'checkpoint_requested:'+step+'/'+checkpoint,{'checkpoint-request.json':data})
    return overview(w,project)


def answer_checkpoint(w,project,step,checkpoint,request_hash,response,decision,by,evidence_id):
    folder=w.folder(project)
    with w.locked(folder):
        state=w.load(project); w.authorized_step(project,state,step)
        if step in state['records']:raise ValueError('Recorded method confirmations cannot be changed.')
        entry=latest_checkpoints(state).get((step,checkpoint))
        pending=next((p for p in pending_checkpoints(state) if p['step']==step),None)
        if not entry or not pending or pending['checkpoint']!=checkpoint or entry.get('response') or entry['request']['sha256']!=request_hash:
            raise ValueError('Response must match this pending project/step/checkpoint/request hash exactly.')
        evidence_id=content(evidence_id,'Owner response reference',300)
        if any(e.get('evidence_id')==evidence_id for e in state['checkpoint_log']):
            raise ValueError('This owner-response reference was already used for another confirmation.')
        if decision not in {'approved','rejected'}:raise ValueError('Explicit approved/rejected decision required; no consent inference.')
        value={'project_id':project,'step':step,'checkpoint':checkpoint,'request_sha256':request_hash,
               'response':content(response,'Exact owner response'),'decision':decision,'by':content(by,'Attribution',300),
               'evidence_id':evidence_id,'recorded_at':datetime.now(timezone.utc).isoformat(),
               'notice':'Operator transcription, not authenticated identity; no run/tool/external authority.'}
        data=encode(value);entry.update(response=reference(w,state,'checkpoint-response.json',data),decision=decision,evidence_id=evidence_id)
        w.commit(folder,state,'checkpoint_answered:'+step+'/'+checkpoint,{'checkpoint-response.json':data})
    return overview(w,project)


def require_confirmations(state,step):
    pending=next((p for p in pending_checkpoints(state) if p['step']==step),None)
    if pending:raise ValueError('Awaiting separate owner confirmation: '+pending['label'])


def correction_values(folder,state):
    values=[]
    for e in state.get('corrections',[]):
        path=local_file(folder,e['path'])
        if digest(path)!=e['sha256']:raise ValueError('Correction metadata hash mismatch.')
        values.append(json.loads(path.read_text()))
    return values


def consumers(state,producer):
    found=set(); changed=True
    while changed:
        changed=False
        for spec in state['steps']:
            if spec['id'] not in found and set(spec['depends_on']) & (found|{producer}):
                found.add(spec['id']);changed=True
    return found


def applicable_corrections(folder,state,step=None):
    return [c for c in correction_values(folder,state) if step is None or step in consumers(state,c['step'])]


def check_correction_review(folder,state,step=None):
    for c in applicable_corrections(folder,state,step):
        if c['kind']=='assumption':
            raise ValueError('Correction '+c['id']+' affects assumptions: use a new reviewed/authorized project; frozen inputs are not rewritten.')


def correct(w,project,correction_id,step,artifact,expected_hash,original,corrected,reason,by,kind='annotation'):
    folder=w.folder(project)
    with w.locked(folder):
        state=w.load(project);identifier(correction_id)
        if step not in state['records']:raise ValueError('Correction must reference an actual recorded method.')
        record=state['records'][step]
        allowed={a['path']:a['sha256'] for a in [record['output'],*record.get('additional_artifacts',[])]}
        if artifact not in allowed or allowed[artifact]!=expected_hash or digest(local_file(folder,artifact))!=expected_hash:
            raise ValueError('Wrong project, artifact identity or hash; scope/design/approval/input files cannot be corrected.')
        if Path(artifact).suffix not in {'.md','.txt','.yaml','.csv'} or re.search(r'checkpoint|authorization|response|request',Path(artifact).name):
            raise ValueError('Only generated text output annotations are allowed, never permission/decision records.')
        original=content(original,'Original excerpt',4000);corrected=content(corrected,'Corrected information',4000)
        body=local_file(folder,artifact).read_text()
        if body.count(original)!=1 or original==corrected:raise ValueError('Anchor exactly one original excerpt and supply different corrected information.')
        if kind not in {'annotation','assumption'}:raise ValueError('Scope/design amendments need a new project, not a correction.')
        old=correction_values(folder,state)
        if any(c['id']==correction_id or (c['artifact']==artifact and c['original']==original and c['corrected']==corrected) for c in old):
            raise ValueError('Duplicate correction; old corrections remain immutable.')
        affected=sorted(consumers(state,step)&(set(state['started'])|set(state['records'])))
        value={'id':correction_id,'project_id':project,'step':step,'artifact':artifact,'original_sha256':expected_hash,
               'original':original,'corrected':corrected,'reason':content(reason,'Correction reason',4000),
               'by':content(by,'Attribution',300),'kind':kind,'affected_started_steps':affected,
               'downstream_review_required':bool(affected),'reauthorization_required':kind=='assumption',
               'created_at':datetime.now(timezone.utc).isoformat(),
               'notice':'Append-only operator assertion. Original bytes, approved scope, design and recorded inputs are unchanged.'}
        data=encode(value);state.setdefault('corrections',[]).append(reference(w,state,'correction.json',data))
        w.commit(folder,state,'correction_recorded:'+correction_id,{'correction.json':data})
    return overview(w,project)


def validate_metadata(folder,state,hub):
    """Hash verification already occurs in load; also bind metadata identities."""
    specs={s['id']:s for s in state['steps']}; history=[]; used=set()
    if not isinstance(state.get('checkpoint_log',[]),list) or not isinstance(state.get('corrections',[]),list):
        raise ValueError('Corrupted Workbench metadata.')
    for entry in state.get('checkpoint_log',[]):
        spec=specs[entry['step']];gate=entry['checkpoint']
        row=hub.by_slug.get(spec['skill']) or hub.by_id.get(spec['skill'])
        request=json.loads(local_file(folder,entry['request']['path']).read_text())
        if digest(local_file(folder,entry['request']['path']))!=entry['request']['sha256'] or any(request[k]!=v for k,v in {'project_id':state['project_id'],'step':entry['step'],'checkpoint':gate,'source_sha256':row['content_hash']['value']}.items()):raise ValueError('Checkpoint request identity/hash mismatch.')
        prior={(e['step'],e['checkpoint']):e for e in history}
        definitions=spec.get('checkpoints',[]);ids=[d['id'] for d in definitions]
        if gate not in ids or any(prior.get((spec['id'],p),{}).get('decision')!='approved' for p in ids[:ids.index(gate)]):raise ValueError('Checkpoint order mismatch.')
        if request.get('label')!=definitions[ids.index(gate)]['label']:
            raise ValueError('Checkpoint label differs from the approved design.')
        content(request.get('request'),'Saved checkpoint request')
        content(request.get('by'),'Saved checkpoint attribution',300)
        if not entry.get('response') and (entry.get('decision') or entry.get('evidence_id')):
            raise ValueError('A decision cannot exist without its exact owner-response artifact.')
        if (spec['id'],gate) in prior and prior[(spec['id'],gate)].get('decision')!='rejected':raise ValueError('Checkpoint duplicated without a rejected predecessor.')
        if entry.get('response'):
            response=json.loads(local_file(folder,entry['response']['path']).read_text())
            if digest(local_file(folder,entry['response']['path']))!=entry['response']['sha256'] or any(response[k]!=v for k,v in {'project_id':state['project_id'],'step':spec['id'],'checkpoint':gate,'request_sha256':entry['request']['sha256'],'decision':entry['decision'],'evidence_id':entry['evidence_id']}.items()) or entry['evidence_id'] in used:raise ValueError('Checkpoint response identity/hash/replay mismatch.')
            used.add(entry['evidence_id'])
            content(response.get('response'),'Saved literal owner response')
            content(response.get('by'),'Saved owner attribution',300)
            content(response.get('evidence_id'),'Saved response reference',300)
            if response.get('decision') not in {'approved','rejected'}:raise ValueError('Invalid saved decision.')
        history.append(entry)
    seen=set()
    for c in correction_values(folder,state):
        r=state['records'][c['step']];refs={a['path']:a['sha256'] for a in [r['output'],*r.get('additional_artifacts',[])]}
        if c['id'] in seen or c['project_id']!=state['project_id'] or refs.get(c['artifact'])!=c['original_sha256'] or digest(local_file(folder,c['artifact']))!=c['original_sha256'] or local_file(folder,c['artifact']).read_text().count(c['original'])!=1:
            raise ValueError('Correction provenance or original hash mismatch.')
        seen.add(c['id'])
        if c.get('kind') not in {'annotation','assumption'} or c.get('reauthorization_required')!=(c['kind']=='assumption'):
            raise ValueError('Correction kind/review requirement mismatch.')
        for key in ('original','corrected','reason','by'):content(c.get(key),'Saved correction '+key,4000)


def validate_record_metadata(folder,spec,record,project_id,hub):
    """Check the same confirmation identities in a sealed run, not just live UI."""
    if 'checkpoints' not in spec:
        return  # Legacy metadata is unknown; never manufacture approvals.
    state={'project_id':project_id,'steps':[spec],'records':{},'started':{spec['id']:True},
           'checkpoint_log':record.get('checkpoints',[]),'corrections':[]}
    validate_metadata(folder,state,hub)
    require_confirmations(state,spec['id'])
    inputs=json.loads(local_file(folder,record['input']['path']).read_text())
    corrections=inputs.get('corrections',[])
    if set(record.get('corrections_acknowledged',[]))!={c['id'] for c in corrections}:
        raise ValueError('Recorded correction acknowledgments differ from actual inputs.')
    for c in corrections:
        original=local_file(folder,c['artifact'])
        if c['project_id']!=project_id or digest(original)!=c['original_sha256'] or original.read_text().count(c['original'])!=1 or c['kind']=='assumption':
            raise ValueError('Invalid correction provenance or unreviewed assumption in sealed input.')


def authorization(w,project,state,plan):
    grants=json.loads((w.root/'hub/workflow-authorizations.json').read_text())['grants']
    grant=next((g for g in grants if g['authorization_id']==state['authorization_id']),None)
    condition='NOT_REGISTERED' if not grant else grant.get('state','INVALID').upper()
    if grant and condition=='ACTIVE':
        try:
            expiry=datetime.fromisoformat(grant['expires_at'].replace('Z','+00:00'))
            if expiry.tzinfo is None or expiry<=datetime.now(timezone.utc):condition='EXPIRED'
        except (ValueError,KeyError,TypeError):condition='INVALID'
    reasons=sorted({s['authorization'].get('reason') for s in plan['steps'] if s['authorization'].get('reason')})
    return {'kind':'authorization_guidance','state':condition,'authorization_id':state['authorization_id'],'project_id':project,
            'expires_at':grant.get('expires_at') if grant else None,
            'currently_usable':plan['status']=='ready_for_codex',
            'reason':'Every new run needs exact owner authorization and registered current source/review/input hashes. '+('Historical validation only; no new application.' if condition=='ARCHIVED' else ''),
            'rejection_reasons':reasons,'skills':[{k:s[k] for k in ('id','skill','skill_id','path','source_sha256')} for s in plan['steps']],
            'excluded':['imported code','external accounts/APIs','customer data','paid tools','outreach'],
            'separate_confirmations':[{ 'step':s['id'],'checkpoints':s.get('checkpoints','UNKNOWN_NOT_RECORDED')} for s in state['steps']],
            'review_checklist':['Read each complete exact original and applicable resources.','Resolve missing inputs and mandatory checkpoints; proof remains explicit.','Review the exact project, objective, brief/design hashes and source/review bindings.','Obtain explicit owner approval; a request or approved input flag grants nothing.','A trusted reviewer registers the expiring grant; use authorize to check it.','Archive only after a validated completion and reviewed policy change.'],
            'notice':'Presentation only; this command never creates, edits, approves or archives a grant.'}


def overview(w,project):
    state=w.load(project);status=w.status(project);folder=w.folder(project)
    status['recommendations']=w.discover(project)
    status['artifacts']=[{'step':k,'input':r['input'],'output':r['output'],'additional':r.get('additional_artifacts',[])} for k,r in state['records'].items()]
    status['export_directory']=str(folder/state['export_directory']) if state.get('export_directory') else None
    status['approval_request']=str(folder/state['approval_ref']) if state.get('approval_ref') else None
    status['authorization_guidance']=authorization(w,project,state,status['plan'])
    return status


def guidance(w,project,state,plan):
    pending=pending_checkpoints(state);folder=w.folder(project)
    corrections=correction_values(folder,state)
    declarations=state['brief'].get('evidence_declarations',{})
    evidence={k:{'status':'UNKNOWN','note':'Not explicitly recorded; not inferred from business text.'} for k in ('customer_proof','campaign_baseline','contact_population','product_compatibility')}
    if isinstance(declarations,dict):evidence.update(deepcopy(declarations))
    method_state = ('REAUTHORIZATION_REQUIRED' if any(c['reauthorization_required'] for c in corrections) else
                    'UNKNOWN_NOT_RECORDED' if not state.get('guidance_version') else
                    'NEEDS_DECLARED_INPUTS' if plan['missing_information'] else
                    'WAITING_FOR_CONFIRMATION' if any(p['method_started'] for p in pending) else
                    'DECLARED_CHECKS_ONLY; ORIGINAL_REQUIREMENTS_UNVERIFIED')
    return {'software_readiness':{'state':plan['status'],'authorized_operations_available':plan['status']=='ready_for_codex' and not any(c['reauthorization_required'] for c in corrections)},
            'method_readiness':{'state':method_state,'declared_missing_inputs':plan['missing_information'],
                'checkpoints':pending,'checkpoint_metadata':'RECORDED' if state.get('guidance_version') else 'UNKNOWN_NOT_RECORDED',
                'original_requirements':'Original-method completeness still requires full-text human/Codex review; metadata is not semantic validation.'},
            'evidence_readiness':evidence,'commercial_readiness':'UNVERIFIED',
            'external_integrations':'NOT_EXECUTED_BY_WORKBENCH',
            'corrections':corrections}
