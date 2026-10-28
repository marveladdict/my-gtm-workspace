"""Version-aware historical/current checks; no original methods or grants executed."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from hub import compatibility as compat
from hub.engine import Hub, ROOT
from hub.multi_skill import check_run, prepare, retrieval_snapshot
from hub.skill_use import document_hash
from hub.workbench import Workbench


class RetrievalVersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()

    def test_three_frozen_cases_keep_status_and_semantics(self):
        for name, status in [('third-request','review_required'),('missing-information','needs_information'),('unavailable-service','blocked')]:
            base=ROOT/'experiments/phase-5-multi-skill/validation/robustness'/name
            saved=json.loads((base/'stdout.json').read_text())
            current=prepare(self.hub,saved['objective'],json.loads((base/'brief.json').read_text()),json.loads((base/'design.json').read_text()))
            def comparable(plan):
                value=retrieval_snapshot(plan)
                for step in value['steps']:step['review'].pop('instruction_application',None)
                return value
            with self.subTest(case=name):
                self.assertEqual(current['status'],status)
                self.assertEqual(comparable(saved),comparable(current))
                self.assertEqual(current['discovery_version'],2)
                self.assertNotIn('discovery_version',saved)

    def test_companion_ranking_changes_are_not_normalized_away(self):
        query='Write cold email copy.'
        old=prepare(Hub(discovery_version=1),query)
        current=prepare(self.hub,query)
        self.assertNotEqual(retrieval_snapshot(old),retrieval_snapshot(current))
        self.assertIn('spam-word-checker',[r['slug'] for r in current['discovery'][0]['result']['results']])

    def test_actual_result_or_source_changes_still_differ(self):
        original=prepare(self.hub,'Define buyer personas.')
        for kind in ('score','source','reason'):
            changed=deepcopy(original);row=changed['discovery'][0]['result']['results'][0]
            if kind=='score':row['score']+=1
            elif kind=='source':row['id']='skill-wrong-source'
            else:row['why']=['Different relevance evidence.']
            with self.subTest(change=kind):self.assertNotEqual(retrieval_snapshot(original),retrieval_snapshot(changed))

    def test_unknown_or_boolean_version_fails_closed(self):
        original=prepare(self.hub,'Define buyer personas.')
        for version in (None,True,False,0,3,'2'):
            changed=deepcopy(original);changed['discovery_version']=version
            with self.subTest(version=version),self.assertRaisesRegex(ValueError,'Unsupported'):retrieval_snapshot(changed)

    def test_projection_does_not_mutate_saved_plan_or_erase_hash_binding(self):
        original=prepare(self.hub,'Define buyer personas.');before=deepcopy(original)
        legacy=deepcopy(original);legacy.pop('discovery_version')
        self.assertEqual(retrieval_snapshot(original),retrieval_snapshot(legacy))
        self.assertEqual(original,before)
        self.assertNotEqual(document_hash(original),document_hash(legacy))

    def test_archived_plan_bytes_still_reject_version_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            project=json.loads((ROOT/'validation/phase-7-5-hands-on/project.json').read_text())['project_id']
            target=Path(tmp)/'run';shutil.copytree(ROOT/'workbench/projects'/project/'run',target)
            p=target/'plan.json';plan=json.loads(p.read_text());plan['discovery_version']=2;p.write_text(json.dumps(plan))
            with self.assertRaisesRegex(PermissionError,'Historical authorization snapshot'):check_run(self.hub,target,minimum=7)


class HistoricalCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.base.cleanup)
        cls.template=Path(cls.base.name)
        areas=['skills-library','catalog','.agents','hub','scripts','experiments/phase-5-multi-skill','validation/phase-7-5-hands-on','workbench/projects/p-6ce38cfb7e0e41228a4e7b4086bfac6c']
        for area in areas:shutil.copytree(ROOT/area,cls.template/area,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))

    def fixture(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name)/'repo';shutil.copytree(self.template,root)
        return root,compat.profile(root)

    def test_exact_historical_reproduction_and_current_behavior_are_separate(self):
        before=(ROOT/'hub/workflow-authorizations.json').read_bytes()
        result=compat.validate(ROOT)
        self.assertEqual(result['status'],'PASS',result.get('reason'))
        self.assertEqual(result['historical_reproducibility']['status'],'PASS')
        self.assertEqual(result['current_behavior']['phase5']['status'],'PASS')
        self.assertEqual(result['current_behavior']['phase75']['status'],'PASS')
        self.assertEqual(result['provenance']['classification'],'EXPECTED_VERSION_EVOLUTION')
        self.assertEqual((ROOT/'hub/workflow-authorizations.json').read_bytes(),before)

    def test_current_only_diagnostic_never_claims_historical_pass(self):
        with patch.object(compat,'historical_reproducibility',side_effect=AssertionError('must not run')):
            result=compat.validate(ROOT,reproduce=False)
        self.assertEqual(result['status'],'CURRENT_ONLY',result.get('reason'))
        self.assertEqual(result['historical_reproducibility']['status'],'NOT_RUN')

    def test_source_mutation_is_not_an_expected_code_change(self):
        root,spec=self.fixture();p=root/'skills-library/gtm-strategy/icp-definer/SKILL.md';p.write_text(p.read_text()+'\nmodified')
        with self.assertRaisesRegex(ValueError,'Unexpected protected'):compat.provenance(root,spec,object_root=ROOT)

    def test_historical_evidence_mutation_cannot_be_hidden_by_reproduction(self):
        root,spec=self.fixture();p=root/'validation/phase-7-5-hands-on/owner-approval.json';p.write_text('{}')
        with self.assertRaisesRegex(ValueError,'Historical evidence changed'):compat.inventory(root,spec,object_root=ROOT)

    def test_inventory_checks_both_added_and_missing_files(self):
        root,spec=self.fixture();extra=root/'validation/phase-7-5-hands-on/unreviewed.json';extra.write_text('{}')
        with self.assertRaisesRegex(ValueError,'coverage changed'):compat.inventory(root,spec,object_root=ROOT)
        extra.unlink();(root/'validation/phase-7-5-hands-on/README.md').unlink()
        with self.assertRaisesRegex(ValueError,'coverage changed'):compat.inventory(root,spec,object_root=ROOT)

    def test_historical_checker_bytes_are_pinned(self):
        root,spec=self.fixture();p=root/compat.CHECKERS['phase75'];p.write_text(p.read_text()+'\n# mutation')
        with self.assertRaisesRegex(ValueError,'Historical checker changed'):compat.profile(root)

    def test_declared_evolution_rejects_later_or_unrelated_software_drift(self):
        for relative in ('hub/engine.py','hub/skill_use.py'):
            root,spec=self.fixture();p=root/relative;p.write_text(p.read_text()+'\n# mutation')
            with self.subTest(path=relative),self.assertRaisesRegex(ValueError,'Unexpected protected'):compat.provenance(root,spec,object_root=ROOT)

    def test_old_grants_cannot_be_changed_or_removed(self):
        for remove in (False,True):
            root,spec=self.fixture();p=root/compat.REGISTRY;registry=json.loads(p.read_text())
            if remove:registry['grants'].pop(0)
            else:registry['grants'][0]['state']='active'
            p.write_text(json.dumps(registry))
            with self.subTest(remove=remove),self.assertRaisesRegex(ValueError,'Historical grant changed'):compat.provenance(root,spec,object_root=ROOT)

    def test_additional_grant_is_exact_pinned_archived_data(self):
        for change in ('modify','append'):
            root,spec=self.fixture();p=root/compat.REGISTRY;registry=json.loads(p.read_text())
            if change=='modify':registry['grants'][-1]['expires_at']='2099-01-01T00:00:00Z'
            else:registry['grants'].append(dict(registry['grants'][-1],authorization_id='unreviewed'))
            p.write_text(json.dumps(registry))
            with self.subTest(change=change),self.assertRaises(ValueError):compat.provenance(root,spec,object_root=ROOT)

    def test_byte_identity_does_not_replace_current_behavior_validation(self):
        spec=compat.profile(ROOT)
        with patch.object(Workbench,'validate',return_value={'status':'PASS','workflow':{'status':'PASS','applications':7,'handoffs':13,'final_contributions':7}}):
            with self.assertRaisesRegex(ValueError,'artifact/handoff'):compat.current_phase75(ROOT,spec)

    def test_symlink_cannot_substitute_identical_evidence(self):
        root,spec=self.fixture();p=root/'validation/phase-7-5-hands-on/owner-approval.json';p.unlink();p.symlink_to(ROOT/'validation/phase-7-5-hands-on/owner-approval.json')
        with self.assertRaisesRegex(ValueError,'Unsafe historical path'):compat.inventory(root,spec,object_root=ROOT)

    def test_missing_historical_commit_does_not_return_a_pass(self):
        spec=compat.profile(ROOT);spec['historical_commit']='0'*40
        with self.assertRaisesRegex(ValueError,'Pinned Git data unavailable'):compat.historical_reproducibility(ROOT,spec)
