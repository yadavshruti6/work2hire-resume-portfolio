import unittest
from portfolio import render_portfolio, THEMES
PHOTO="data:image/png;base64,iVBORw0KGgo="
BASE={"name":"Asha Rao","headline":"Developer","email":"a@example.com","skills":["Python"],"projects":[{"name":"P","description":"d"}]}
class CircularPhoto(unittest.TestCase):
 def test_all_themes_layouts_photo_and_initials(self):
  for theme in THEMES:
   for layout in ("modern","minimal","bento","editorial"):
    for prof in (dict(BASE,photo=PHOTO),dict(BASE)):
     h=render_portfolio(prof,theme=theme,layout=layout)
     self.assertIn("GLOBAL: profile photo/initials strictly circular 1:1",h)
     self.assertIn(".avatar,.avatar.initials{width:clamp(200px,26vw,280px)!important;height:clamp(200px,26vw,280px)!important;aspect-ratio:1/1!important;border-radius:50%!important;object-fit:cover!important;object-position:center!important;overflow:hidden;flex-shrink:0}",h)
     self.assertIn(".photo-ring{border-radius:50%!important;overflow:hidden;flex-shrink:0;aspect-ratio:1/1}",h)
     self.assertIn(".avatar-sm,.initials-sm{width:58px!important;height:58px!important;aspect-ratio:1/1!important;border-radius:50%!important",h)
 def test_no_noncircular_final_override_and_landing(self):
  import pathlib
  idx=pathlib.Path("index.html").read_text()
  self.assertIn("#photoprev img{width:76px;height:76px;aspect-ratio:1/1;border-radius:50%;object-fit:cover;object-position:center",idx)
  h=render_portfolio(dict(BASE,photo=PHOTO))
  final=h.split("GLOBAL: profile photo")[1]
  self.assertNotIn("999px 999px",final.split("</style>")[0])
if __name__=="__main__": unittest.main()
