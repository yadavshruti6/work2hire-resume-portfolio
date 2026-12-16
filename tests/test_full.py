"""Comprehensive tests: parser, portfolio, API errors, 20 synthetic resumes.
Run: python -m unittest discover -s tests -v   (needs pypdf installed)
"""
import io, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
from parser import parse_resume_text, extract_pdf_text
from portfolio import render_portfolio
from generate import generate, UploadError, MAX_BYTES


def make_pdf(pages):
    """Minimal text PDF (Helvetica) from list of page strings."""
    objects, offsets = [], []
    def esc(t):
        return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    content_ids, page_ids = [], []
    n = 3
    for page in pages:
        lines = page.split("\n")
        stream = "BT /F1 11 Tf 50 780 Td 14 TL " + " ".join(
            f"({esc(l)}) Tj T*" for l in lines) + " ET"
        objects.append((n, f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream"))
        content_ids.append(n); n += 1
        objects.append((n, f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
                           f"/Contents {content_ids[-1]} 0 R /Resources << /Font << /F1 1 0 R >> >> >>"))
        page_ids.append(n); n += 1
    kids = " ".join(f"{i} 0 R" for i in page_ids)
    all_objs = [(1, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"),
                (2, f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>")] + objects
    all_objs.append((n, "<< /Type /Catalog /Pages 2 0 R >>"))
    out = b"%PDF-1.4\n"
    for num, body in sorted(all_objs):
        offsets.append((num, len(out)))
        out += f"{num} 0 obj\n{body}\nendobj\n".encode()
    xref = len(out)
    size = n + 1
    out += f"xref\n0 {size}\n0000000000 65535 f \n".encode()
    off = dict(offsets)
    for i in range(1, size):
        out += f"{off.get(i, 0):010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {size} /Root {n} 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    return out


def multipart(data, filename="resume.pdf"):
    b = "----w2hboundary"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"resume\"; "
            f"filename=\"{filename}\"\r\nContent-Type: application/pdf\r\n\r\n").encode() \
        + data + f"\r\n--{b}--\r\n".encode()
    return f"multipart/form-data; boundary={b}", body


RESUMES = []
for i in range(20):
    skills = ["Python, Flask, SQL", "React, JavaScript, CSS", "Java, SQL, Git",
              "Node.js, Express, MongoDB"][i % 4]
    pages = [f"Candidate Number{i}\nSoftware Developer\ncand{i}@example.com | +91 90000 0000{i}\n"
             f"Summary\nDeveloper number {i} building web applications.\n"
             f"Technical Skills\n{skills}\n"
             + (f"Experience\nIntern at Company{i} (2025) - built features\n" if i % 3 else "")
             + (f"Projects\nProject{i} - a useful application\n" if i % 2 else "")
             + f"Education\nB.Tech, Institute {i}, 2027\n"]
    if i % 5 == 4:
        pages.append("Certifications\nCloud Certificate\nAchievements\nHackathon finalist\n")
    RESUMES.append(pages)


class TestSyntheticResumes(unittest.TestCase):
    def test_20_resumes_end_to_end(self):
        for i, pages in enumerate(RESUMES):
            ct, body = multipart(make_pdf(pages))
            r = generate(ct, body)
            self.assertEqual(r["profile"]["email"], f"cand{i}@example.com", i)
            self.assertTrue(r["profile"]["skills"], i)
            self.assertIn("Candidate", r["portfolio_html"])
            self.assertIn("processing_ms", r)

    def test_missing_sections_hidden_not_invented(self):
        p = parse_resume_text("Jo Lee\nDesigner\njo@example.com\nSkills\nHTML, CSS\n")
        html = render_portfolio(p)
        for absent in ("Projects", "Education", "Experience"):
            self.assertNotIn(absent, html)

    def test_skills_no_false_positive_from_experience(self):
        p = parse_resume_text("Ana Rao\nDeveloper\nana@example.com\nTechnical Skills\nPython, SQL\n"
                              "Experience\nMigrated a React and Kubernetes platform\n")
        self.assertIn("Python", p["skills"])
        self.assertNotIn("React", p["skills"])
        self.assertNotIn("Kubernetes", p["skills"])

    def test_inline_heading_and_caps(self):
        p = parse_resume_text("ANA RAO\nDeveloper\nana@example.com\nTECHNICAL SKILLS: Python, Flask\n"
                              "EDUCATION\nB.Tech, XYZ, 2027\n")
        self.assertEqual(p["name"], "Ana Rao")
        self.assertIn("Flask", p["skills"])
        self.assertTrue(p["education"])

    def test_xss_escaped_and_unsafe_link_not_rendered_raw(self):
        p = parse_resume_text("Jo Lee\nDesigner\njo@example.com\nSkills\nHTML\n")
        p["name"] = "<script>alert(1)</script>"
        self.assertNotIn("<script>alert", render_portfolio(p))


class TestApiErrors(unittest.TestCase):
    def assert_status(self, status, ct, body):
        with self.assertRaises(UploadError) as cm:
            generate(ct, body)
        self.assertEqual(cm.exception.status, status)

    def test_non_pdf_extension_415(self):
        self.assert_status(415, *multipart(b"hello", "resume.txt"))

    def test_renamed_non_pdf_415(self):
        self.assert_status(415, *multipart(b"not a pdf at all", "resume.pdf"))

    def test_empty_file_400(self):
        self.assert_status(400, *multipart(b"", "resume.pdf"))

    def test_missing_field_400(self):
        self.assert_status(400, "multipart/form-data; boundary=x", b"--x--\r\n")

    def test_corrupted_pdf_422(self):
        self.assert_status(422, *multipart(b"%PDF-1.4 garbage not really a pdf"))

    def test_scanned_no_text_422(self):
        self.assert_status(422, *multipart(make_pdf([""])))

    def test_too_many_pages_422(self):
        self.assert_status(422, *multipart(make_pdf(["Name Here\nx@example.com\nSkills\nPython\n"] * 21)))

    def test_oversized_413(self):
        big = b"%PDF" + b"0" * (4 * 1024 * 1024 + 10)
        self.assert_status(413, *multipart(big))

    def test_extract_sample_pdf(self):
        data = open(os.path.join(os.path.dirname(__file__), "..", "sample", "sample-resume.pdf"), "rb").read()
        self.assertIn("Kabir", extract_pdf_text(data))


if __name__ == "__main__":
    unittest.main()


class UploadLimitRegression(unittest.TestCase):
    def test_limit_under_vercel_body_cap(self):
        # Vercel rejects request bodies > ~4.5 MB before the function runs
        # (FUNCTION_PAYLOAD_TOO_LARGE); advertised limit must stay below it.
        self.assertLessEqual(MAX_BYTES, int(4.4 * 1024 * 1024))

    def test_frontend_label_picker_and_limit(self):
        html = open("index.html").read()
        self.assertIn('<label id="pick" for="file"', html)
        self.assertIn("4*1024*1024", html)
        self.assertNotIn("8*1024*1024", html)
