from pathlib import Path
import unittest
root=Path(__file__).resolve().parents[1]/'harness-template/.github'
class ReviewInstructionTests(unittest.TestCase):
 def test_required_review_dimensions(self):
  text=(root/'copilot-instructions.md').read_text().lower()
  for term in ['correctness','security','error handling','maintainability','human approval']:
   self.assertIn(term,text)
 def test_path_specific_instructions(self):
  for filename in ['java-review.instructions.md','workflow-review.instructions.md']:
   text=(root/'instructions'/filename).read_text()
   self.assertTrue(text.startswith('---\n'))
   self.assertIn('applyTo:',text)
 def test_no_automated_approval(self):
  self.assertIn('does not replace independent human approval',(root/'copilot-instructions.md').read_text())
