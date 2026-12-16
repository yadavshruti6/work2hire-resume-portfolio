"""Vercel serverless entry: POST /api/generate (same logic as app.py)."""
import cgi, json, os, sys
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import extract_pdf_text, parse_resume_text
from portfolio import render_portfolio

MAX_BYTES = 8 * 1024 * 1024

class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        self._send(200, {"status": "ok"})
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > MAX_BYTES:
                raise ValueError("File too large (max 8 MB)")
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers,
                environ={"REQUEST_METHOD": "POST",
                         "CONTENT_TYPE": self.headers.get("Content-Type", "")})
            item = form["resume"] if "resume" in form else None
            if item is None or not getattr(item, "filename", ""):
                raise ValueError("Please choose a PDF resume")
            if not item.filename.lower().endswith(".pdf"):
                raise ValueError("Only PDF resumes are supported")
            data = item.file.read()
            if not data.startswith(b"%PDF"):
                raise ValueError("That file is not a valid PDF")
            profile = parse_resume_text(extract_pdf_text(data))
            self._send(200, {"profile": profile, "portfolio_html": render_portfolio(profile)})
        except Exception as exc:
            self._send(400, {"error": str(exc)})
