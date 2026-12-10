from pathlib import Path
import unittest
import yaml

ROOT=Path(__file__).resolve().parents[1]
HARNESS=ROOT/'.github/workflows/reusable-pr-validation.yml'
CALLER=ROOT/'harness_core/templates/java-maven/.github/workflows/pr-validation.yml'

class WorkflowContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.htext=HARNESS.read_text();cls.ctext=CALLER.read_text()
        cls.h=yaml.safe_load(cls.htext);cls.c=yaml.safe_load(cls.ctext)
    def test_reusable_entry_point(self):
        self.assertIn('workflow_call:',self.htext)
        self.assertEqual(self.h['permissions']['contents'],'read')
    def test_caller_only_delegates(self):
        self.assertEqual(list(self.c['jobs']),['validate'])
        self.assertIn('reusable-pr-validation.yml@main',self.ctext)
        self.assertNotIn('mvn ',self.ctext)
    def test_unit_tests_do_not_execute_verify(self):
        unit=self.h['jobs']['unit-tests']
        commands='\n'.join(step.get('run','') for step in unit['steps'])
        self.assertIn('clean test',commands)
        self.assertIn('-Dtest=',commands)
        self.assertNotIn('clean verify',commands)
        self.assertIn('failIfNoTests=true',commands)
    def test_scanners_are_separate_required_jobs(self):
        self.assertEqual(set(self.h['jobs']),{'unit-tests','static-analysis','dependency-scan','secret-scan'})
        self.assertNotIn('continue-on-error: true',self.htext)
    def test_no_privileged_pr_trigger(self):
        self.assertNotIn('pull_request_target',self.htext+self.ctext)
        self.assertNotIn('deploy', '\n'.join(self.h['jobs']))
