from pathlib import Path
import unittest
import yaml

PATH = Path(__file__).resolve().parents[1] / '.github/workflows/pr-validation.yml'

class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=PATH.read_text()
        cls.doc=yaml.safe_load(cls.raw)
    def test_four_required_jobs(self):
        self.assertEqual(set(self.doc['jobs']),{'build-and-unit-tests','static-analysis','dependency-scan','secret-scan'})
    def test_read_only_permissions(self):
        self.assertEqual(self.doc['permissions'],{'contents':'read'})
    def test_no_pull_request_target(self):
        self.assertNotIn('pull_request_target',self.raw)
    def test_scanners_are_blocking(self):
        self.assertNotIn('continue-on-error: true',self.raw)
        self.assertIn('-DfailBuildOnCVSS=7',self.raw)
        self.assertIn('-DfailOnError=true',self.raw)
    def test_pr_event_and_no_deploy(self):
        self.assertIn('pull_request:',self.raw)
        self.assertNotIn('deploy-prod',self.raw)
