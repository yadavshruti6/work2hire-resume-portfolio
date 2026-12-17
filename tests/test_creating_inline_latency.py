import os, unittest
ROOT=os.path.join(os.path.dirname(__file__),"..")
INDEX=open(os.path.join(ROOT,"index.html"),encoding="utf-8").read()
TEMPLATE=open(os.path.join(ROOT,"templates","index.html"),encoding="utf-8").read()
class CreatingInline(unittest.TestCase):
    def test_copies_identical(self): self.assertEqual(INDEX,TEMPLATE)
    def test_classy_inline_state_no_modal(self):
        for m in ('id="creating"','Your resume is converting into your portfolio','class="shimmer"','role="status"'):
            self.assertIn(m,INDEX)
        for gone in ('aria-modal="true"','modal-overlay','id="progressBar"'):
            self.assertNotIn(gone,INDEX)
    def test_shown_and_hidden_with_creating(self):
        self.assertIn("c.classList.toggle('show',!!on)",INDEX)
        self.assertIn("}finally{busy=false;setCreating(false);}",INDEX)
    def test_latency_warmup_and_deferred_panels(self):
        self.assertIn("function warmApi()",INDEX); self.assertIn("selectedFile=f;warmApi();",INDEX)
        self.assertIn("requestAnimationFrame(()=>{renderProjImgPanel();renderStudio();",INDEX)
        self.assertIn("xhr.timeout=60000",INDEX)
    def test_direct_preview(self):
        self.assertIn("$('frameWrap').scrollIntoView({behavior:'auto',block:'start'})",INDEX)
if __name__=="__main__": unittest.main()
