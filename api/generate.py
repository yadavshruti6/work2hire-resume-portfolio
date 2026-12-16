"""Vercel serverless entry: POST /api/generate (same logic as app.py).

Vercel maps api/generate.py to /api/generate automatically, so no
rewrite in vercel.json is needed (a rewrite to /api/generate.py made
the root app.py handler answer 404 "Not found").
"""
import json
import os
import time
import sys
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import extract_pdf_text, parse_resume_text
from portfolio import render_portfolio

MAX_BYTES = 4 * 1024 * 1024  # Vercel serverless body limit is ~4.5 MB

class UploadError(ValueError):
    """Client error with an HTTP status (400/413/415/422)."""
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def read_resume_upload(content_type, body):
    """Return (filename, bytes) for the 'resume' multipart field.

    Uses the stdlib email parser instead of the removed-in-3.13 cgi module.
    """
    headers = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n"
    ).encode()
    message = BytesParser(policy=policy.default).parsebytes(headers + body)
    if not message.is_multipart():
        raise UploadError("Please choose a PDF resume", 400)
    for part in message.iter_parts():
        if part.get_param("name", header="content-disposition") != "resume":
            continue
        filename = part.get_filename() or ""
        if not filename:
            raise UploadError("Please choose a PDF resume", 400)
        return filename, part.get_payload(decode=True) or b""
    raise UploadError("Please choose a PDF resume", 400)


def generate(content_type, body):
    filename, data = read_resume_upload(content_type, body)
    if not filename.lower().endswith(".pdf"):
        raise UploadError("Only PDF resumes are supported", 415)
    if not data:
        raise UploadError("The uploaded file is empty", 400)
    if not data.startswith(b"%PDF"):
        raise UploadError("That file is not a valid PDF", 415)
    if len(data) > MAX_BYTES:
        raise UploadError("File too large (max 4 MB)", 413)
    started = time.perf_counter()
    try:
        text = extract_pdf_text(data)
    except ValueError as exc:  # password / scanned / too many pages
        raise UploadError(str(exc), 422) from exc
    except Exception as exc:  # corrupted PDF internals
        raise UploadError("Could not read this PDF; it may be corrupted", 422) from exc
    profile = parse_resume_text(text)
    return {"profile": profile, "portfolio_html": render_portfolio(profile),
            "processing_ms": round((time.perf_counter() - started) * 1000, 1)}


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
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise UploadError("Invalid upload request", 400)
            if length <= 0:
                raise UploadError("Please choose a PDF resume", 400)
            if length > MAX_BYTES + 65536:  # multipart overhead allowance
                raise UploadError("File too large (max 4 MB)", 413)
            body = self.rfile.read(length)
            self._send(200, generate(self.headers.get("Content-Type", ""), body))
        except UploadError as exc:
            self._send(exc.status, {"error": str(exc)})
        except Exception:  # never leak stack traces / internals
            self._send(500, {"error": "Something went wrong while generating your portfolio. Please try again."})
