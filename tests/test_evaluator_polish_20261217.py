import sys, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))
import generate as G

def multipart(fn, data):
    b = "testboundary"
    body = (f'--{b}\r\nContent-Disposition: form-data; name="resume"; '
            f'filename="{fn}"\r\nContent-Type: application/octet-stream\r\n\r\n'
            ).encode() + data + f"\r\n--{b}--\r\n".encode()
    return f"multipart/form-data; boundary={b}", body

class ErrorMessages(unittest.TestCase):
    def err(self, fn, data):
        ct, body = multipart(fn, data)
        with self.assertRaises(G.UploadError) as cm:
            G.generate(ct, body)
        return cm.exception

    def test_corrupt_docx_says_docx_not_pdf(self):
        e = self.err("r.docx", b"PK" + b"garbage" * 20)
        self.assertIn("DOCX", str(e)); self.assertEqual(e.status, 422)

    def test_corrupt_pdf_says_pdf(self):
        e = self.err("r.pdf", b"%PDF-1.4 garbage")
        self.assertIn("PDF", str(e))

    def test_missing_dependency_not_blamed_on_user(self):
        with mock.patch.object(G, "extract_pdf_text",
                               side_effect=ImportError("No module named pypdf")):
            e = self.err("r.pdf", b"%PDF-1.4 x")
        self.assertEqual(e.status, 500)
        self.assertIn("requirements.txt", str(e))
        self.assertNotIn("corrupted", str(e))

    def test_missing_file_mentions_both_formats(self):
        with self.assertRaises(G.UploadError) as cm:
            G.generate("multipart/form-data; boundary=x", b"--x--\r\n")
        self.assertIn("PDF or DOCX", str(cm.exception))

    def test_local_server_drains_oversized(self):
        s = (ROOT / "app.py").read_text()
        self.assertIn("def _drain", s)
        self.assertEqual(s.count("self._drain(length)"), 2)

if __name__ == "__main__":
    unittest.main()
