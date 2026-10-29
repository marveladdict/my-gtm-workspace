"""Targeted negative checks for the new preauthorization evidence boundary."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('phase8_check', HERE / 'check_evidence.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class EvidenceBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.project = json.loads((HERE / 'pilot/project.json').read_text())['project_id']
        self.state = check.Workbench(check.ROOT).load(self.project)
        self.packet = json.loads((HERE / 'pilot/approval-request.json').read_text())

    def test_actual_pending_boundary(self):
        check.check_boundary(self.state, self.packet, self.project)

    def test_fabricated_grant_or_started_method_rejected(self):
        for key, value in [('authorization_id', 'fabricated'), ('started', {'icp': {}}), ('records', {'icp': {}}), ('final', {'path': 'fake.md'})]:
            state = deepcopy(self.state)
            state[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check.check_boundary(state, self.packet, self.project)

    def test_fabricated_checkpoint_rejected(self):
        self.state['checkpoints'] = [{'response': 'approved'}]
        with self.assertRaises(ValueError):
            check.check_boundary(self.state, self.packet, self.project)

    def test_cross_project_reuse_rejected(self):
        with self.assertRaisesRegex(ValueError, 'identity'):
            check.check_boundary(self.state, self.packet, 'p-different')

    def test_scope_change_even_with_rebound_hash_rejected(self):
        self.packet['design']['steps'].pop()
        self.packet['design_sha256'] = check.document_hash(self.packet['design'])
        with self.assertRaisesRegex(ValueError, 'Design'):
            check.check_boundary(self.state, self.packet, self.project)

    def test_packet_hash_change_rejected(self):
        self.packet['brief_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'binding'):
            check.check_boundary(self.state, self.packet, self.project)


if __name__ == '__main__':
    unittest.main()
