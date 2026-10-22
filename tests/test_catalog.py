"""Regression checks for the audit tool, using fictional inputs and temporary copies."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('catalog_tool', Path(__file__).resolve().parents[1] / 'scripts/catalog.py')
catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalog)


class ExtractionTests(unittest.TestCase):
    def test_folded_description(self):
        result = catalog.frontmatter('---\nname: fictional-test\ndescription: >-\n  First line\n  second line\n---\n# Test\n')
        self.assertEqual(result['status'], 'valid_supported_subset')
        self.assertEqual(result['description'], 'First line second line')

    def test_corrupted_frontmatter_is_not_valid(self):
        result = catalog.frontmatter('---\n## Preamble\n```bash\necho example\n```\n---\nname: fake\n')
        self.assertEqual(result['status'], 'invalid')

    def test_missing_and_duplicate_metadata(self):
        self.assertEqual(catalog.frontmatter('# Fictional reference')['status'], 'missing')
        result = catalog.frontmatter('---\nname: sample\nname: other\ndescription: Example\n---\n')
        self.assertEqual(result['status'], 'invalid')

    def test_complex_yaml_requires_review(self):
        result = catalog.frontmatter('---\nname: sample\ndescription: [not, a, string]\n---\n')
        self.assertEqual(result['status'], 'unsupported_yaml')

    def test_install_target_is_not_inferred_from_random_body_url(self):
        self.assertIsNone(catalog.upstream('Example: https://github.com/example/demo'))
        text = '## Install\n\n```bash\nnpx skills add example/demo --skill fictional\n```\n'
        self.assertEqual(catalog.upstream(text), 'https://github.com/example/demo')

    def test_reference_roles_and_line_evidence(self):
        path = catalog.ROOT / 'skills-library/fictional/example/SKILL.md'
        text = 'Run `python3 scripts/fictional.py`.\nSave `output.csv`.\nIf present, read `references/optional.md`.\nRead `{{SKILL_DIR}}/references/example.md`.\n'
        refs = {r['target']: r for r in catalog.references(path, text)}
        self.assertEqual(refs['scripts/fictional.py']['status'], 'missing_companion')
        self.assertEqual(refs['output.csv']['status'], 'input_output_example_or_unresolved')
        self.assertEqual(refs['references/optional.md']['status'], 'conditional_or_optional_absent')
        self.assertEqual(refs['{{SKILL_DIR}}/references/example.md']['status'], 'external_or_placeholder_path')
        self.assertEqual(refs['scripts/fictional.py']['line'], 1)

    def test_markdown_paths_are_not_mangled_or_double_counted(self):
        path = catalog.ROOT / 'skills-library/fictional/example/SKILL.md'
        refs = catalog.references(path, 'Read [references/demo.md](references/demo.md#section).')
        self.assertEqual([r['target'] for r in refs], ['references/demo.md'])
        self.assertEqual(refs[0]['status'], 'missing_companion')

    def test_single_brace_external_placeholder_is_unresolved(self):
        path = catalog.ROOT / 'skills-library/fictional/example/SKILL.md'
        refs = catalog.references(path, 'Read `{SKILL_BASE}/references/demo.md`.')
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]['status'], 'external_or_placeholder_path')


class ValidationFailureTests(unittest.TestCase):
    """Mutations must fail in a disposable copy, never in collected source files."""
    @classmethod
    def setUpClass(cls):
        cls.original_root = catalog.ROOT
        cls.temp = tempfile.TemporaryDirectory(prefix='gtm-catalog-tests-')
        cls.copy = Path(cls.temp.name) / 'repo'
        shutil.copytree(cls.original_root, cls.copy, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        (cls.copy / '.git').symlink_to(cls.original_root / '.git', target_is_directory=True)

    @classmethod
    def tearDownClass(cls):
        catalog.ROOT = cls.original_root
        cls.temp.cleanup()

    def setUp(self):
        catalog.ROOT = self.copy
        self.catalog_path = self.copy / 'catalog/skills.json'
        self.original_catalog = self.catalog_path.read_bytes()

    def tearDown(self):
        self.catalog_path.write_bytes(self.original_catalog)
        catalog.ROOT = self.original_root

    def mutate(self, action):
        data = json.loads(self.original_catalog)
        action(data['skills'])
        self.catalog_path.write_text(catalog.encoded(data))
        return catalog.validate()

    def test_duplicate_id_fails(self):
        errors = self.mutate(lambda rows: rows[1].update(id=rows[0]['id']))
        self.assertIn('Duplicate stable IDs', errors)

    def test_missing_catalog_entry_fails(self):
        self.assertIn('Filesystem/catalog coverage mismatch', self.mutate(lambda rows: rows.pop()))

    def test_hash_mismatch_fails(self):
        def corrupt(rows):
            rows[0]['content_hash']['value'] = '0' * 64
        self.assertTrue(any('incorrect hash' in e for e in self.mutate(corrupt)))

    def test_unresolved_relationship_fails(self):
        self.assertTrue(any('Unresolved/self-related' in e for e in self.mutate(lambda rows: rows[0]['related_skill_ids'].append('fictional-missing-id'))))

    def test_activation_fails(self):
        self.assertTrue(any('activated' in e for e in self.mutate(lambda rows: rows[0].update(activation_status='active'))))

    def test_source_loss_fails(self):
        data = json.loads(self.original_catalog)
        path = self.copy / data['skills'][0]['path']
        contents = path.read_bytes()
        try:
            path.write_bytes(contents + b'\nfictional corruption\n')
            self.assertTrue(any('incorrect hash' in e for e in catalog.validate()))
        finally:
            path.write_bytes(contents)

    def test_credential_pattern_is_reported_without_value(self):
        path = self.copy / 'fictional-secret-test.txt'
        fake = 'gh' + 'p_' + 'A' * 40
        try:
            path.write_text(fake)
            findings = catalog.credential_findings()
            self.assertTrue(any(row['path'] == path.name for row in findings))
            self.assertNotIn(fake, json.dumps(findings))
        finally:
            path.unlink()


if __name__ == '__main__':
    unittest.main()
