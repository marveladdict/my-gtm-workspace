"""Small Workbench operations over its existing immutable transaction store.

Operator metadata records supplied statements; it cannot authenticate a human,
verify business evidence, or replace run policy. No imported code is executed.
"""
from datetime import datetime, timezone
from pathlib import Path

from .multi_skill import digest, local_file, ordered
from .skill_use import document_hash


class Usability:
    def overview(self, project):
        result = self.status(project)
        result['recommendations'] = self.discover(project)
        return result

    def prepare_workflow(self, project, draft):
        from .workbench import encoded, text, token
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            self.editable(state)
            if state['steps']:
                raise ValueError('Prepare requires an empty design; existing plans are not replaced.')
            if not isinstance(draft, dict) or set(draft) != {'steps', 'queries'}:
                raise ValueError('Draft needs only steps and queries. It cannot contain approvals.')
            for spec in ordered(draft['steps']):
                token(spec['id'])
                text(spec.get('expects'), 'Expected output')
                text(spec.get('handoff_contract'), 'Handoff contract')
            state.update(steps=draft['steps'], queries=draft['queries'], authorization_id=None)
            plan = self.plan(project, state)  # existing discovery, graph and resource checks
            state['status'] = self.derive(state, plan)
            state['plan_ref'] = self.ref(state, 'plan.json')
            self.commit(folder, state, 'workflow_draft_prepared', {'plan.json': encoded(plan), 'draft.json': encoded(draft)})
        return self.status(project)

    def pending(self, state):
        return next((c for c in state.get('checkpoints', []) if not c.get('response')), None)

    def checkpoint(self, project, step, label, request, actor):
        from .workbench import encoded, text
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            self.authorized_step(project, state, step)
            if step not in state['started'] or step in state['records'] or self.pending(state):
                raise ValueError('Start an unfinished step and resolve the pending checkpoint first.')
            checkpoints = state.setdefault('checkpoints', [])
            spec = next(s for s in self.plan(project,state)['steps'] if s['id']==step)
            gates = ['Campaign direction', 'Subject line and opening sentence', 'Body structure']
            same = [c for c in checkpoints if c['step']==step]
            if Path(spec['path']).parent.name == 'campaign-copywriting':
                if len(same) >= 3:
                    raise ValueError('All three copy checkpoints are already recorded.')
                label = 'Campaign Copywriting — ' + gates[len(same)]
            self.decision_guard(state)
            c = {'id': 'cp-' + str(len(checkpoints) + 1), 'step': step,
                 'label': text(label, 'Checkpoint label'), 'request': text(request, 'Decision request', 12000),
                 'actor': text(actor, 'Operator'), 'response': None}
            c.update(project_id=project, source_sha256=next(s['source_sha256'] for s in self.plan(project,state)['steps'] if s['id']==step),
                     recorded_at=datetime.now(timezone.utc).isoformat())
            c['request_sha256'] = document_hash(c)
            c['path'] = self.ref(state, 'checkpoint.json')
            checkpoints.append(c)
            self.commit(folder, state, 'checkpoint_requested', {'checkpoint.json': encoded(c)})
        return c

    def respond(self, project, checkpoint, request_sha256, response, actor, decision):
        from .workbench import encoded, text
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            c = self.pending(state)
            if not c or c['id'] != checkpoint or c['request_sha256'] != request_sha256:
                raise ValueError('Pending checkpoint identity/hash mismatch; responses cannot be replayed.')
            if decision not in {'confirm', 'revise', 'block'}:
                raise ValueError('Decision must be confirm, revise or block.')
            text(response, 'Exact owner response', 12000)
            # Preserve exact bytes, including leading/trailing whitespace.
            c['response'] = {'text': response, 'actor': text(actor, 'Owner attribution'), 'decision': decision,
                             'request_sha256': request_sha256, 'checkpoint': checkpoint,
                             'recorded_at': datetime.now(timezone.utc).isoformat()}
            c['response_path'] = self.ref(state, 'response.json')
            self.commit(folder, state, 'checkpoint_response_recorded', {'response.json': encoded(c['response'])})
        return c

    def decision_guard(self, state):
        if self.pending(state):
            raise ValueError('Awaiting your confirmation: ' + self.pending(state)['label'])
        if any(c.get('response', {}).get('decision') != 'confirm' for c in state.get('checkpoints', [])):
            raise ValueError('A checkpoint requests revision or blocks work. Start a revised project; do not infer confirmation.')

    def correct(self, project, artifact, source_sha256, original, corrected, explanation, actor):
        from .workbench import encoded, text
        folder = self.folder(project)
        with self.locked(folder):
            state = self.load(project)
            # Restrict corrections to actual recorded output, never inputs, scope,
            # authority, checkpoints, workflow design or arbitrary files.
            producer = next((s for s, r in state['records'].items() if r['output']['path'] == artifact), None)
            if producer is None:
                raise ValueError('Corrections may annotate recorded method outputs only; scope/design changes need a new project.')
            path = local_file(folder, artifact)
            if source_sha256 != digest(path) or state['files'].get(artifact) != source_sha256:
                raise ValueError('Correction source hash mismatch.')
            original = text(original, 'Exact erroneous excerpt', 12000)
            corrected = text(corrected, 'Corrected information', 12000)
            if original not in path.read_text() or corrected == original:
                raise ValueError('Correction must identify an actual excerpt and different corrected information.')
            corrections = state.setdefault('corrections', [])
            if any(c['artifact'] == artifact and c['original'] == original for c in corrections):
                raise ValueError('Duplicate correction; preserve the first amendment for review.')
            affected = {producer}
            for spec in ordered(state['steps']):
                if set(spec['depends_on']) & affected:
                    affected.add(spec['id'])
            c = {'id': 'correction-' + str(len(corrections)+1), 'project_id': project,
                 'artifact': artifact, 'source_sha256': source_sha256, 'original': original, 'corrected': corrected,
                 'explanation': text(explanation, 'Correction explanation', 12000), 'actor': text(actor, 'Attribution'),
                 'recorded_at': datetime.now(timezone.utc).isoformat(),
                 'downstream_review': sorted(affected - {producer}),
                 'policy': 'Operator-supplied correction; not independently verified. Annotation only. Original inputs/outputs remain unchanged. Review downstream assumptions; changed scope/design requires a new authorized project.'}
            c['path'] = self.ref(state, 'correction.json')
            corrections.append(c)
            self.commit(folder, state, 'correction_appended', {'correction.json': encoded(c)})
        return c

    def correction_guard(self, state, step=None):
        if any(step is None or step in c['downstream_review'] for c in state.get('corrections', [])):
            raise ValueError('Correction requires downstream review. Preserve this run; use a new reviewed/authorized project for affected assumptions.')

    def usability_status(self, project, state, plan):
        pending = self.pending(state)
        grant = None
        if state.get('authorization_id'):
            from .workbench import load_json
            registry = load_json(self.root / 'hub/workflow-authorizations.json')
            grant = next((g for g in registry['grants'] if g['authorization_id']==state['authorization_id']), None)
        auth = {'id': state.get('authorization_id'), 'state': 'NOT_REGISTERED' if grant is None else grant['state'].upper(),
                'expires_at': grant.get('expires_at') if grant else None,
                'usable_for_new_application': bool(plan['steps']) and all(s['authorization']['status']=='approved' for s in plan['steps'])}
        if grant and grant['state']=='active':
            try:
                expiry = datetime.fromisoformat(grant['expires_at'].replace('Z','+00:00'))
                if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):auth['state']='EXPIRED'
            except (ValueError,KeyError,TypeError):auth['state']='INVALID'
        evidence = {k: {'status':'UNKNOWN', 'note':'Not explicitly recorded; business prose is not verified evidence.'}
                    for k in ('customer_proof','campaign_baseline','contact_population')}
        evidence.update(state.get('evidence_readiness', {}))
        return {'pending_checkpoint': pending, 'checkpoint_tracking': 'RECORDED' if 'checkpoints' in state else 'NOT_RECORDED',
                'readiness': {'software': self.derive(state,plan), 'method': 'AWAITING_CONFIRMATION' if pending else 'UNKNOWN; inspect original requirements and records',
                              'evidence': evidence, 'external_integrations':'NOT_EXECUTED', 'commercial':'UNVERIFIED'},
                'authorization': auth, 'corrections': state.get('corrections', []),
                'artifacts': {'outputs':{s:r['output']['path'] for s,r in state['records'].items()},
                              'inputs':state['started'], 'approval_request':state.get('approval_ref'),
                              'final_export':state.get('export_directory')}}

    def evidence_status(self, project, key, status, note, actor):
        from .workbench import encoded, text
        if key not in {'customer_proof','campaign_baseline','contact_population'} or status not in {'UNKNOWN','MISSING','SUPPLIED_UNVERIFIED'}:
            raise ValueError('Use an explicit evidence key and UNKNOWN, MISSING or SUPPLIED_UNVERIFIED; no verification is inferred.')
        folder=self.folder(project)
        with self.locked(folder):
            state=self.load(project)
            entry={'status':status,'note':text(note,'Evidence note',12000),'actor':text(actor,'Attribution')}
            state.setdefault('evidence_readiness',{})[key]=entry
            self.commit(folder,state,'evidence_readiness_recorded',{'evidence.json':encoded({'key':key,**entry})})
        return self.status(project)
