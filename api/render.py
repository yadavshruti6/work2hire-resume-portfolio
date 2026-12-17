"""Vercel entry: POST /api/render (Review-Profile re-render)."""
import json, os, sys
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from generate import RENDER_MAX, SECURITY_HEADERS, UploadError, render_profile

class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in SECURITY_HEADERS:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        try:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise UploadError("Invalid profile data", 400)
            if length <= 0:
                raise UploadError("Invalid profile data", 400)
            if length > RENDER_MAX:
                raise UploadError("Edited profile is too large", 413)
            self._send(200, render_profile(self.rfile.read(length)))
        except UploadError as exc:
            self._send(exc.status, {"error": str(exc)})
        except Exception:
            self._send(500, {"error": "Could not update your portfolio. Please try again."})

    def log_message(self, *args):
        pass
