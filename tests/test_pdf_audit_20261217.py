import unittest
from parser import parse_resume_text, extract_docx_text
from portfolio import render_portfolio
import io, zipfile

class PdfAudit(unittest.TestCase):
    def test_heading_aliases(self):
        p=parse_resume_text("Jane Doe\nEngineer\njane@example.com.\nEmployment History\nIntern ABC 2025\nTechnical Expertise\nPython, React\nSelected Work\nApp\n- Built it\nCertifications & Awards\nAWS Cert")
        self.assertEqual(p["email"],"jane@example.com")
        self.assertTrue(p["experience"]); self.assertIn("Python",p["skills"])
        self.assertTrue(p["projects"]); self.assertTrue(p["certifications"])
    def test_project_subtitle_rendered(self):
        h=render_portfolio({"name":"Jane Doe","headline":"Engineer","projects":[{"title":"Chat App","subtitle":"Python, Flask, PostgreSQL","details":["Realtime"]}]})
        self.assertIn("PostgreSQL",h)
    def test_multiple_contact_links(self):
        h=render_portfolio({"name":"Jane Doe","headline":"Engineer","links":["https://kaggle.com/jane","https://medium.com/@jane"]})
        self.assertIn("kaggle.com",h); self.assertIn("medium.com",h)
    def test_docx_hyperlink_rels(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("word/document.xml",'<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Jane Doe Software Engineer with enough resume text here</w:t></w:r></w:p></w:body></w:document>')
            z.writestr("word/_rels/document.xml.rels",'<Relationships><Relationship Target="https://github.com/janedoe"/></Relationships>')
        self.assertIn("github.com/janedoe",extract_docx_text(buf.getvalue()))
if __name__=="__main__": unittest.main()
