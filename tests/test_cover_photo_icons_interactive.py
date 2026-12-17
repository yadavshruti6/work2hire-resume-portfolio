import unittest
from portfolio import render_portfolio
PHOTO="data:image/png;base64,iVBORw0KGgo="
P={"name":"Sample Candidate","headline":"Full Stack Developer","about":"About text that is long. "*30,
"email":"a@example.com","phone":"+91 9999999999","photo":PHOTO,
"skills":["React.js","react","NodeJS","node.js","Python"],
"skill_groups":{"Frontend":["React.js","CSS"],"Backend":["react","NodeJS"]},
"projects":[{"title":"AgriSense-AI (Python, OpenCV)","details":["Crop leaf disease detection https://github.com/x/agri"]},
{"title":"Smart Attendance (Flask)","details":["Face recognition attendance"]},
{"title":"Trelloban (React)","details":["Kanban task board"]}],
"experience":[{"title":"Intern","details":["Work"]}],
"links":["https://github.com/yadavshruti6","https://www.linkedin.com/in/x"]}
class T(unittest.TestCase):
 def test_clean_cards(self):
  h=render_portfolio(P);self.assertEqual(h.count('class="card proj'),3)
 def test_covers_rich_labelled_offline(self):
  h=render_portfolio(P)
  self.assertNotIn("Illustration",h);self.assertNotIn("art-cover",h)
  self.assertIn("Crop leaf disease detection",h)
 def test_one_bigger_photo(self):
  h=render_portfolio(P)
  self.assertEqual(h.count(PHOTO),1)
  self.assertIn("clamp(200px,26vw,280px)",h);self.assertIn("border-radius:50%!important",h);self.assertNotIn("about-photo",h.split("</style>")[1])
 def test_icons_no_view_code(self):
  h=render_portfolio(P)
  self.assertNotIn("View code",h);self.assertIn("brand-ic",h)
  self.assertIn("mailto:a@example.com",h);self.assertIn("tel:+919999999999",h)
  self.assertGreaterEqual(h.count("brand-ic"),4)
 def test_interactive_dedupe_no_repeat(self):
  h=render_portfolio(P)
  self.assertIn("typingRole",h);self.assertIn("data-roles",h)
  self.assertIn("counted=new WeakSet",h);self.assertIn("tilt",h)
  self.assertIn("proj-featured",h);self.assertNotIn("Featured project",h)
  self.assertNotIn("about-features",h.split("</style>")[1])
  # React appears once as skill chip text in grid (badges/typing may repeat name in data)
  grid=h.split("id=\"skillGrid\"")[1].split("</section>")[0];self.assertEqual(grid.count(">React<"),1)
 def test_font_premium(self):
  h=render_portfolio(P);self.assertIn("Playfair Display",h);self.assertIn("Manrope",h)
if __name__=="__main__":unittest.main()
