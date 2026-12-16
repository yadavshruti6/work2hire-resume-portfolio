"""Vercel serverless entry: POST /api/generate (same logic as app.py).

Vercel maps api/generate.py to /api/generate automatically, so no
rewrite in vercel.json is needed (a rewrite to /api/generate.py made
the root app.py handler answer 404 "Not found").
"""
import json
import os
import sys
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import extract_pdf_text, parse_resume_text
from portfolio import render_portfolio

MAX_BYTES = 8 * 1024 * 1024


def read_resume_upload(content_type, body):
    """Return (filename, bytes) for the 'resume' multipart field.

    Uses the stdlib email parser instead of the removed-in-3.13 cgi module.
    """
    headers = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n"
    ).encode()
    message = BytesParser(policy=policy.default).parsebytes(headers + body)
    if not message.is_multipart():
        raise ValueError("Please choose a PDF resume")
    for part in message.iter_parts():
        if part.get_param("name", header="content-disposition") != "resume":
            continue
        filename = part.get_filename() or ""
        if not filename:
            raise ValueError("Please choose a PDF resume")
        return filename, part.get_payload(decode=True) or b""
    raise ValueError("Please choose a PDF resume")


def generate(content_type, body):
    filename, data = read_resume_upload(content_type, body)
    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF resumes are supported")
    if not data.startswith(b"%PDF"):
        raise ValueError("That file is not a valid PDF")
    profile = parse_resume_text(extract_pdf_text(data))
    return {"profile": profile, "portfolio_html": render_portfolio(profile)}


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
            body = self.rfile.read(length)
            self._send(200, generate(self.headers.get("Content-Type", ""), body))
        except Exception as exc:  # friendly error, never a stack trace
            self._send(400, {"error": str(exc)})
