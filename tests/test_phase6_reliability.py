"""Negative paths and batch invariants, not GTM quality assertions."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from hub.engine import Hub, ROOT
from hub.multi_skill import ordered, prepare


class ReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.hub=Hub()

    def test_discovery_repeats_are_equal(self):
        request='Define buyer personas for a fictional maintenance product.'
        expected=self.hub.discover(request)
        for _ in range(12): self.assertEqual(self.hub.discover(request),expected)

    def test_long_valid_request_and_boundary(self):
        prefix='Define buyer personas for a fictional manufacturer. '
        request=(prefix+'This is invented context. '*100)[:2000]
        self.assertTrue(self.hub.discover(request)['results'])
        with self.assertRaises(ValueError):self.hub.discover(request+'x')

    def test_invalid_discovery_types_fail_cleanly(self):
        for request in (None,False,0,{},[],['ICP']):
            with self.subTest(request=request),self.assertRaises(ValueError):self.hub.discover(request)

    def test_invalid_limits_fail_cleanly(self):
        for limit in (None,False,-1,0,21,1.5,'5'):
            with self.subTest(limit=limit),self.assertRaises(ValueError):self.hub.discover('Define ICP.',limit)

    def test_explicit_invalid_steps_not_treated_as_absent(self):
        for steps in (None,False,0,'',{},'icp'):
            with self.subTest(steps=steps),self.assertRaisesRegex(ValueError,'steps'):
                prepare(self.hub,'Define ICP.',{'fictional':True},{'steps':steps})

    def test_malformed_graph_nodes_get_validation_errors(self):
        for steps in ([None],[42],[[]],[{}],[{'id':[],'depends_on':[]}],[{'id':{},'depends_on':[]}]):
            with self.subTest(steps=steps),self.assertRaises(ValueError):ordered(steps)

    def test_wide_graph_keeps_every_dependency_before_consumer(self):
        steps=[{'id':f's{i}','depends_on':[f's{i-1}'] if i else []} for i in range(200)]
        self.assertEqual(ordered(list(reversed(steps))),steps)

    def test_cycle_and_unknown_producer_are_rejected(self):
        for deps in (['a'],['unknown']):
            with self.subTest(deps=deps),self.assertRaises(ValueError):ordered([{'id':'a','depends_on':deps}])

    def cli(self,*args):
        return subprocess.run([sys.executable,'-B',str(ROOT/'scripts/hub.py'),*args],cwd=ROOT,capture_output=True,text=True,timeout=30)

    def test_workflow_check_wrong_top_level_json_has_no_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            run=Path(tmp)/'run';shutil.copytree(ROOT/'experiments/phase-5-multi-skill/scenario-1',run)
            original=(run/'run.json').read_bytes()
            for value in (None,[],42,'invalid'):
                (run/'run.json').write_text(json.dumps(value))
                proc=self.cli('workflow-check',str(run),'--json')
                with self.subTest(value=value):
                    self.assertEqual(proc.returncode,2,proc.stderr)
                    self.assertNotIn('Traceback',proc.stderr)
                    self.assertIn('JSON object',proc.stderr)
            (run/'run.json').write_bytes(original)

    def test_corrupted_json_is_rejected_at_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'broken.json';p.write_text('{broken')
            proc=self.cli('workflow-plan','Define ICP.','--brief',str(p),'--json')
            self.assertEqual(proc.returncode,2)
            self.assertNotIn('Traceback',proc.stderr)

    def test_missing_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            run=Path(tmp)/'run';shutil.copytree(ROOT/'experiments/phase-5-multi-skill/scenario-1',run)
            (run/'applications/icp/output.md').unlink()
            proc=self.cli('workflow-check',str(run),'--json')
            self.assertEqual(proc.returncode,2)
            self.assertIn('Missing',proc.stderr)

    def test_catalog_and_review_top_level_schema_rejected_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for area in ('catalog','skills-library','hub','.agents'):
                shutil.copytree(ROOT/area,root/area,ignore=shutil.ignore_patterns('__pycache__'))
            for relative in ('catalog/skills.json','hub/skill-use-reviews.json'):
                path=root/relative;original=path.read_bytes()
                for value in (None,[],42,'not an object'):
                    path.write_text(json.dumps(value))
                    with self.subTest(path=relative,value=value),self.assertRaisesRegex(ValueError,'schema|catalog|JSON object'):
                        Hub(root)
                path.write_bytes(original)


if __name__=='__main__':unittest.main()
