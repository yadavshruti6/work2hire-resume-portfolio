import os, unittest
ROOT = os.path.join(os.path.dirname(__file__), '..')
IDX = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
TPL = open(os.path.join(ROOT, 'templates', 'index.html'), encoding='utf-8').read()

class DirectToPortfolio(unittest.TestCase):
    def test_copies_identical(self):
        self.assertEqual(IDX, TPL)
    def test_build_redirects_straight_to_frame(self):
        self.assertIn("$('frameWrap').scrollIntoView({behavior:'auto',block:'start'})", IDX)
        self.assertNotIn("$('example').scrollIntoView", IDX)
        self.assertIn('id="frameWrap" tabindex="-1"', IDX)
        self.assertIn('#frameWrap{scroll-margin-top:84px', IDX)
    def test_portfolio_first_no_marketing_middle(self):
        ex = IDX[IDX.index('id="example"'):IDX.index('id="features"')]
        self.assertLess(ex.index('id="frameWrap"'), ex.index('class="example-list"'))
        self.assertLess(ex.index('id="frameWrap"'), ex.index('Take the full tour.'))
        self.assertLess(ex.index('id="frameWrap"'), ex.index('id="projImgPanel"'))
        self.assertLess(ex.index('id="preview"'), ex.index('class="toolbar"'))
    def test_secondary_controls_tucked_in_more_options(self):
        ex = IDX[IDX.index('id="example"'):IDX.index('id="features"')]
        more = ex.index('<details class="more-tools">')
        for cid in ('id="fullscreen"','id="copyHtml"','id="printBtn"','id="zoomSel"','id="densitySel"'):
            self.assertGreater(ex.index(cid), more)
        for cid in ('id="download"','id="open"','id="theme2"','id="layout2"'):
            self.assertLess(ex.index(cid), more)
    def test_failed_regen_keeps_previous_summary(self):
        gen = IDX[IDX.index('async function generate()'):IDX.index("$('generate').onclick")]
        self.assertNotIn("busy=true;$('summary')", gen)
        self.assertIn("$('summary').innerHTML='';$('sectionsLine')", gen)
    def test_preview_nav_goes_to_frame(self):
        self.assertIn("a.getAttribute('href')==='#example'", IDX)
        self.assertIn('Change design', IDX); self.assertIn('Review profile', IDX)

if __name__ == '__main__':
    unittest.main()
