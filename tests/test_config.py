import copy
import unittest
from pathlib import Path
import yaml
from harness_core.config import validate_config, ConfigurationError

TEMPLATE = Path(__file__).resolve().parents[1] / 'harness_core/templates/java-maven/.release-harness/config.yaml'

class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.config = yaml.safe_load(TEMPLATE.read_text())
    def test_valid_template(self):
        self.assertEqual(validate_config(self.config), self.config)
    def test_missing_reviewer_rejected(self):
        self.config['review']['reviewers'] = []
        with self.assertRaises(ConfigurationError): validate_config(self.config)
    def test_optional_approval_is_rejected(self):
        self.config['approvals']['business'] = 'optional'
        with self.assertRaises(ConfigurationError): validate_config(self.config)
    def test_unsupported_language_rejected(self):
        self.config['project']['language'] = 'node'
        with self.assertRaises(ConfigurationError): validate_config(self.config)
    def test_invalid_schema_rejected(self):
        self.config['schema_version'] = True
        with self.assertRaises(ConfigurationError): validate_config(self.config)
