import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from setup_pr_governance import make_ruleset
class TestRuleset(unittest.TestCase):
 def test_required_controls(self):
  p=make_ruleset('main',['a','b','c','d'])
  self.assertEqual(p['enforcement'],'active')
  self.assertEqual(p['conditions']['ref_name']['include'],['refs/heads/main'])
  self.assertEqual({r['type'] for r in p['rules']},{'deletion','non_fast_forward','pull_request','required_status_checks'})
 def test_invalid_checks(self):
  with self.assertRaises(ValueError):make_ruleset('main',['a','a','b','c'])
