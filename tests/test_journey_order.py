import os,unittest
ROOT=os.path.join(os.path.dirname(__file__),'..')
IDX=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
class JourneyOrder(unittest.TestCase):
 def test_section_order_upload_review_design_preview_features_faq_cta(self):
  ids=['id="create"','id="how"','id="result"','id="themes"','id="example"','id="features"','id="faq"','YOUR NEXT MOVE DESERVES A BETTER INTRODUCTION.']
  pos=[IDX.index(i) for i in ids];self.assertEqual(pos,sorted(pos))
 def test_journey_stepper_five_steps(self):
  for t in ('Upload Resume','Review Profile','Choose Design','Preview','Download &amp; Share'):self.assertIn(t,IDX)
  self.assertIn('class="journey"',IDX)
 def test_no_duplicate_showcase_or_stats(self):
  self.assertNotIn('id="mock2"',IDX);self.assertNotIn('hero-chips" aria',IDX)
  self.assertEqual(IDX.count('id="studioGrid"'),1)
 def test_review_before_design_before_preview_controls(self):
  self.assertLess(IDX.index('id="reviewPanel"'),IDX.index('id="studioGrid"'))
  self.assertLess(IDX.index('id="studioGrid"'),IDX.index('id="preview"'))
  self.assertLess(IDX.index('id="preview"'),IDX.index('id="features"'))
 def test_preview_shown_and_hidden_with_result(self):
  self.assertIn("$('example').style.display='block'",IDX)
  self.assertIn("$('example').style.display='none'",IDX)
  self.assertIn('Upload your resume first',IDX)
if __name__=='__main__':unittest.main()
