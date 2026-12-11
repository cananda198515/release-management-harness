import tempfile
import unittest
from pathlib import Path
from harness_core.copilot_review_setup import manage, desired, install_instructions, SetupError
class Tests(unittest.TestCase):
 def test_plan_offline(self):
  def fail(*args):raise AssertionError('network used')
  self.assertEqual(manage('owner/repo',api=fail)['action'],'plan')
 def test_create_then_reuse(self):
  state={}; calls=[]
  def api(args,payload=None):
   calls.append(args)
   if '--method' in args:
    state['value']=dict(__import__('json').loads(payload),id=42,source_type='Repository')
    return state['value']
   if args[-1].endswith('includes_parents=false'):
    return [{'name':'release-harness-copilot-review','id':42,'source_type':'Repository'}] if state else []
   return state['value']
  self.assertEqual(manage('owner/repo',action='apply',confirm=True,api=api)['action'],'created')
  self.assertEqual(manage('owner/repo',action='apply',confirm=True,api=api)['action'],'unchanged')
  self.assertEqual(sum('--method' in a for a in calls),1)
 def test_verify_missing(self):
  self.assertFalse(manage('owner/repo',action='verify',api=lambda args:[])['configured'])
 def test_apply_requires_confirmation(self):
  with self.assertRaises(SetupError):manage('owner/repo',action='apply',api=lambda args:[])
 def test_install_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'pom.xml').write_text('test')
   self.assertEqual(install_instructions(root),'installed')
   self.assertEqual(install_instructions(root),'already-installed')
   (root/'.github/copilot-instructions.md').write_text('custom')
   with self.assertRaises(SetupError):install_instructions(root)
 def test_payload(self):
  self.assertEqual(desired('main')['rules'][0]['parameters'],{'review_on_push':True,'review_draft_pull_requests':False})
