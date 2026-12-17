"""Resume -> Portfolio web app. Run: python app.py  (http://localhost:8000)"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "api"))
from generate import COMBINED_MAX, RENDER_MAX, SECURITY_HEADERS, UploadError, encode_json, generate, render_profile

MAX_BYTES = 4 * 1024 * 1024  # Vercel serverless body limit is ~4.5 MB
INDEX = open(os.path.join(os.path.dirname(__file__), "templates", "index.html"), encoding="utf-8").read()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8", head=False):
        data = body.encode() if isinstance(body, str) else body
        encoding = None
        if len(data) > 8192 and ctype.startswith(("text/html", "application/json")) \
                and "gzip" in (self.headers.get("Accept-Encoding") or "").lower():
            import gzip as _gzip
            data, encoding = _gzip.compress(data, 6), "gzip"
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        if encoding:
            self.send_header("Content-Encoding", encoding)
            self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(data)))
        for k, v in SECURITY_HEADERS:
            self.send_header(k, v)
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def do_HEAD(self):
        # Health checks / link checkers use HEAD; answer like GET, no body.
        if urlparse(self.path).path in ("/", "/index.html", "/health", "/api/health"):
            self._send(200, "", head=True)
        else:
            self._send(404, "", head=True)

    def do_GET(self):
        path = urlparse(self.path).path  # ignore ?query (cache-busters etc.)
        if path in ("/", "/index.html"):
            self._send(200, INDEX)
        elif path == "/sample/sample-resume.pdf":
            path = os.path.join(os.path.dirname(__file__), "sample", "sample-resume.pdf")
            with open(path, "rb") as fh:
                self._send(200, fh.read(), "application/pdf")
        elif path in ("/health", "/api/health", "/api/generate", "/api/generate-portfolio", "/api/render", "/api/render-profile"):  # GET = warm-up ping, same as Vercel
            self._send(200, json.dumps({"status": "ok"}, separators=(",", ":")), "application/json")
        elif path.startswith("/api/"):
            self._send(404, json.dumps({"error": "Not found"}, separators=(",", ":")), "application/json")
        else:
            not_found = os.path.join(os.path.dirname(__file__), "404.html")
            with open(not_found, encoding="utf-8") as fh:
                self._send(404, fh.read())

    def _drain(self, length):
        # Read and discard an oversized body (capped) before answering,
        # so the client gets the 413 instead of a dropped connection.
        remaining = min(length, 16 * 1024 * 1024)
        while remaining > 0:
            chunk = self.rfile.read(min(65536, remaining))
            if not chunk:
                break
            remaining -= len(chunk)

    def do_POST(self):
        # Accept both paths: Vercel may route /api/generate.py here.
        if urlparse(self.path).path.rstrip("/") in ("/api/render", "/api/render-profile"):
            try:
                try:
                    length = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    raise UploadError("Invalid profile data", 400)
                if length <= 0:
                    raise UploadError("Invalid profile data", 400)
                if length > RENDER_MAX:
                    self._drain(length)
                    raise UploadError("Edited profile is too large", 413)
                result = render_profile(self.rfile.read(length))
                return self._send(200, json.dumps(result, ensure_ascii=False, separators=(",", ":")), "application/json")
            except UploadError as exc:
                return self._send(exc.status, json.dumps({"error": str(exc)}, ensure_ascii=False, separators=(",", ":")), "application/json")
            except Exception:
                return self._send(500, json.dumps({"error": "Could not update your portfolio."}, separators=(",", ":")), "application/json")
        if urlparse(self.path).path.rstrip("/") not in ("/api/generate", "/api/generate.py", "/api/generate-portfolio"):
            return self._send(404, json.dumps({"error": "Not found"}, separators=(",", ":")), "application/json")
        try:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise UploadError("Invalid upload request", 400)
            if length <= 0:
                raise UploadError("Please choose a PDF or DOCX resume", 400)
            if length > COMBINED_MAX + 65536:
                self._drain(length)
                raise UploadError("Resume and photo together are too large (max 4.3 MB combined).", 413)
            result = generate(self.headers.get("Content-Type", ""), self.rfile.read(length))
            self._send(200, json.dumps(result, ensure_ascii=False, separators=(",", ":")), "application/json")
        except UploadError as exc:
            self._send(exc.status, json.dumps({"error": str(exc)}, ensure_ascii=False, separators=(",", ":")), "application/json")
        except Exception:
            self._send(500, json.dumps({"error": "Something went wrong while generating your portfolio. Please try again."}, separators=(",", ":")), "application/json")

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Resume -> Portfolio running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
