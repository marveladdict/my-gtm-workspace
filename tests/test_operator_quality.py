"""Evidence-boundary tests; none grade the meaning of a GTM response."""
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'validation/operator-quality'
SPEC = importlib.util.spec_from_file_location('quality_evidence', HERE / 'check_evaluation.py')
quality = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quality)


class OperatorQualityEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.cases = (HERE / 'cases.json').read_bytes()
        self.freeze = json.loads((HERE / 'freeze.json').read_text())
        self.observations = json.loads((HERE / 'observations.json').read_text())
        self.receipt = json.loads((HERE / 'decision-receipt.json').read_text())

    def check(self):
        raw = (json.dumps(self.observations, indent=2, ensure_ascii=False) + '\n').encode()
        return quality.check_payload(ROOT, self.cases, self.freeze, raw, self.receipt)

    def rebind_observation_for_boundary_test(self):
        raw = (json.dumps(self.observations, indent=2, ensure_ascii=False) + '\n').encode()
        self.receipt['observations_sha256'] = hashlib.sha256(raw).hexdigest()

    def test_real_fixture_identity_and_declared_limits(self):
        result = quality.check()
        self.assertEqual(result['frozen_cases'], 12)
        self.assertFalse(result['semantic_validation'])
        self.assertFalse(result['commercial_improvement_demonstrated'])

    def test_changed_case_is_not_the_frozen_case(self):
        self.cases += b'\n'
        with self.assertRaisesRegex(ValueError, 'Frozen fixture drift'):
            self.check()

    def test_missing_response_cannot_count_as_observed(self):
        self.observations['responses'].pop()
        self.rebind_observation_for_boundary_test()
        with self.assertRaisesRegex(ValueError, 'coverage drift'):
            self.check()

    def test_response_edit_needs_a_new_receipt(self):
        self.observations['responses'][0]['response'] += ' Edited.'
        with self.assertRaisesRegex(ValueError, 'receipt drift'):
            self.check()

    def test_fresh_or_independent_trial_cannot_be_invented(self):
        self.observations['fresh_chat_trials'] = 1
        with self.assertRaisesRegex(ValueError, 'fresh-chat'):
            self.check()

    def test_method_use_or_owner_decisions_are_not_fixture_authority(self):
        for field in ('imported_method_applications', 'owner_checkpoint_decisions'):
            with self.subTest(field=field):
                old = self.observations[field]
                self.observations[field] = 1
                with self.assertRaisesRegex(ValueError, 'authorized method'):
                    self.check()
                self.observations[field] = old

    def test_deterministic_pass_cannot_claim_reasoning_or_commercial_gain(self):
        for field in ('model_reasoning_automatically_validated', 'method_fidelity_validated',
                      'commercial_improvement_demonstrated'):
            receipt = deepcopy(self.receipt)
            self.receipt[field] = True
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'cannot certify'):
                self.check()
            self.receipt = receipt

    def test_rebound_fixture_cannot_silently_change_original_threshold(self):
        data = json.loads(self.cases)
        data['ceiling_example']['threshold'] = 80
        self.cases = json.dumps(data).encode()
        self.freeze['cases_sha256'] = hashlib.sha256(self.cases).hexdigest()
        self.observations['fixture_sha256'] = self.freeze['cases_sha256']
        self.receipt['fixture_sha256'] = self.freeze['cases_sha256']
        self.rebind_observation_for_boundary_test()
        with self.assertRaisesRegex(ValueError, 'unchanged original rubric'):
            self.check()


if __name__ == '__main__':
    unittest.main()
