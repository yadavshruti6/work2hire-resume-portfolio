import pathlib, unittest
root=pathlib.Path(__file__).resolve().parents[1]
class Polish(unittest.TestCase):
 def test_review_labels(self):
  s=(root/'index.html').read_text(); self.assertIn("experience:'Experience'",s); self.assertNotIn("k.slice(0,-1)",s)
 def test_upload_limit_hint(self):
  self.assertIn('Resume + photo together under 4.3 MB',(root/'index.html').read_text())
 def test_accent_syncs_theme(self):
  self.assertIn("$('accentPick').value=t[2]",(root/'index.html').read_text())
 def test_copies_identical(self):
  self.assertEqual((root/'index.html').read_bytes(),(root/'templates/index.html').read_bytes())
if __name__=='__main__': unittest.main()
