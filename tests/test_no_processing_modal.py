"""Spinner-only generation: no modal/popup/progress/skeleton, no artificial
delay, inline errors, and the fast multipart path used for latency.
Run: python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))
from generate import read_fields, _fast_read_fields  # noqa: E402

INDEX = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
TEMPLATE = open(os.path.join(ROOT, "templates", "index.html"),
                encoding="utf-8").read()


def _mp(fields, boundary="----w2htest"):
    body = b""
    for name, filename, data in fields:
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'.encode()
        if filename is not None:
            body += f'; filename="{filename}"'.encode()
        body += b"\r\n\r\n" + data + b"\r\n"
    return (f"multipart/form-data; boundary={boundary}",
            body + f"--{boundary}--\r\n".encode())


class NoProcessingModal(unittest.TestCase):
    def test_index_copies_identical(self):
        self.assertEqual(INDEX, TEMPLATE)

    def test_no_modal_popup_progress_skeleton_markup_or_css(self):
        for gone in ('id="processModal"', "modal-overlay", "modal-card",
                     'aria-modal="true"', 'id="progressWrap"',
                     'id="progressBar"', 'id="genSkeleton"', "gen-skeleton",
                     "Connecting the dots", "Uploading Resume",
                     "Extracting Information", "Organising Profile",
                     "showProcess", "hideProcess", "setStage", "setProgress",
                     "processError", "Loading the demo"):
            self.assertNotIn(gone, INDEX, gone)

    def test_button_spinner_creating_only(self):
        for marker in ("function setCreating(on)", "btn-spin", "Creating…",
                       "setCreating(true)", "aria-busy",
                       "#generate{min-width:min(248px,100%)}"):
            self.assertIn(marker, INDEX, marker)
        # duplicate submissions blocked while busy
        self.assertIn("if(busy||!selectedFile)return;", INDEX)
        self.assertIn("b.disabled=on||!selectedFile", INDEX)

    def test_loading_state_always_resets_and_errors_inline(self):
        self.assertIn("}finally{busy=false;setCreating(false);}", INDEX)
        self.assertIn("$('err').textContent=", INDEX)
        self.assertIn("$('retry').style.display='inline-block'", INDEX)

    def test_no_artificial_delay_before_portfolio(self):
        gen = INDEX[INDEX.index("async function generate()"):]
        gen = gen[:gen.index("document.querySelectorAll('a[href=\"#example\"")]
        self.assertNotIn("setTimeout", gen)
        self.assertIn("$('result').style.display='block'", gen)
        self.assertIn("$('frameWrap').scrollIntoView({behavior:'auto',block:'start'})", gen)  # direct to preview
        # preview iframe is assigned once via applyCustom, not twice
        self.assertNotIn("$('preview').srcdoc=portfolio;\n  $('result')", gen)


class FastMultipart(unittest.TestCase):
    def test_fast_path_fields_binary_unicode_empty(self):
        ct, body = _mp([("resume", "José Résumé.pdf", b"%PDF \x00\xff\r\nx"),
                        ("theme", None, b"cream-gold"),
                        ("photo", "p.png", b"")])
        fields = read_fields(ct, body)
        self.assertEqual(fields["resume"][0], "José Résumé.pdf")
        self.assertEqual(fields["resume"][1], b"%PDF \x00\xff\r\nx")
        self.assertEqual(fields["theme"], ("", b"cream-gold"))
        self.assertEqual(fields["photo"], ("p.png", b""))
        self.assertIsNotNone(_fast_read_fields(ct, body))

    def test_quoted_boundary_and_semicolon_filename(self):
        ct, body = _mp([("resume", "a;b c.pdf", b"%PDF y")])
        ct = 'multipart/form-data; boundary="----w2htest"'
        self.assertEqual(read_fields(ct, body)["resume"],
                         ("a;b c.pdf", b"%PDF y"))

    def test_unusual_bodies_fall_back(self):
        # transfer-encoded part: fast path declines, email parser decodes
        body = (b"--x\r\nContent-Disposition: form-data; name=\"resume\"; "
                b"filename=\"r.pdf\"\r\nContent-Transfer-Encoding: base64"
                b"\r\n\r\nJVBERiB4\r\n--x--\r\n")
        ct = "multipart/form-data; boundary=x"
        self.assertIsNone(_fast_read_fields(ct, body))
        self.assertEqual(read_fields(ct, body)["resume"], ("r.pdf", b"%PDF x"))

    def test_compact_json_responses(self):
        api = open(os.path.join(ROOT, "api", "generate.py")).read()
        app = open(os.path.join(ROOT, "app.py")).read()
        self.assertIn('separators=(",", ":")', api)
        self.assertIn('separators=(",", ":")', app)


if __name__ == "__main__":
    unittest.main()
