"""Behavioral retrieval regressions; never invoke imported skills or services."""
import json
from pathlib import Path
import unittest

from hub.engine import Hub, ROOT


class ImprovedDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()

    def selected(self, request):
        return [row['slug'] for row in self.hub.discover(request)['results']]

    def test_saved_regressions_keep_primary_and_requested_complements(self):
        cases = json.loads((ROOT / 'validation/discovery-improvements/original-cases.json').read_text())['cases']
        for case in cases:
            with self.subTest(case=case['id']):
                selected = self.selected(case['request'])
                self.assertEqual(selected[0], case['primary_expected'])
                self.assertTrue(set(case['expected']) <= set(selected))

    def test_campaign_numbers_do_not_request_campaign_design(self):
        selected = self.selected('Diagnose campaign metrics: 3200 delivered, 24 replies, 1 meeting.')
        self.assertEqual(selected[0], 'outbound-analyst')
        self.assertNotIn('outbound-campaign-architect', selected)

    def test_fixed_offer_does_not_request_offer_development(self):
        selected = self.selected('A/B test an email with the offer fixed.')
        self.assertEqual(selected[0], 'experiment-design')
        self.assertNotIn('offer-definer', selected)

    def test_company_and_contact_fit_remain_separate(self):
        selected = self.selected('Define ideal customer criteria and buyer roles.')
        self.assertEqual(selected[:2], ['icp-definer', 'persona-definer'])

    def test_lifecycle_qualification_is_not_an_icp_task(self):
        selected = self.selected('Define lead qualification and lifecycle handoff processes.')
        self.assertEqual(selected[0], 'revops')
        self.assertNotIn('icp-definer', selected)

    def test_hyphenated_and_plural_task_wording(self):
        for query in ['Plan single-variable experiments.', 'Plan single variable experiments.']:
            self.assertEqual(self.selected(query)[0], 'experiment-design')
        self.assertEqual(self.selected('Write LinkedIn follow-ups.')[0], 'linkedin-sequence')

    def test_unassociated_specific_metadata_can_retrieve_a_second_task(self):
        selected = self.selected('Define an ICP and perform differential review.')
        self.assertIn('icp-definer', selected)
        self.assertIn('differential-review', selected)

    def test_negated_or_completed_artifact_does_not_become_a_task(self):
        for query in ['Do not create an ICP; define buyer roles.', 'We already have an ICP; define buyer roles.']:
            selected = self.selected(query)
            self.assertEqual(selected[0], 'persona-definer')
            self.assertNotIn('icp-definer', selected)

    def test_local_request_retains_honest_dependency_evidence(self):
        result = self.hub.discover('Plan Clay enrichment offline without credentials.')
        self.assertEqual(result['results'][0]['slug'], 'the-clay-expert')
        self.assertEqual(result['results'][0]['instruction_use']['classification'], 'installation_pointer')
        self.assertTrue(result['interpretation']['constraints'])
        self.assertFalse(result['safety']['external_actions'])
        self.assertFalse(result['safety']['imported_skills_executed'])

    def test_unknown_requests_abstain_despite_generic_verbs(self):
        for query in ['Write a poem about a tree.', 'Plan a birthday party.', 'What is the capital of Spain?']:
            self.assertEqual(self.selected(query), [])

    def test_multi_task_combines_explicit_provider_and_copy(self):
        selected = self.selected('Plan enrichment in Clay, then draft personalized cold email copy.')
        self.assertIn('the-clay-expert', selected)
        self.assertIn('campaign-copywriting', selected)


if __name__ == '__main__':
    unittest.main()
