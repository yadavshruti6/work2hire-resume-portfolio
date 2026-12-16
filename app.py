"""Resume -> Portfolio web app. Run: python app.py  (http://localhost:8000)"""
import cgi, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from parser import extract_pdf_text, parse_resume_text
from portfolio import render_portfolio

MAX_BYTES = 8 * 1024 * 1024
INDEX = open(os.path.join(os.path.dirname(__file__), "templates", "index.html"), encoding="utf-8").read()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, INDEX)
        elif self.path == "/health":
            self._send(200, json.dumps({"status": "ok"}), "application/json")
        else:
            self._send(404, json.dumps({"error": "Not found"}), "application/json")

    def do_POST(self):
        if self.path != "/api/generate":
            return self._send(404, json.dumps({"error": "Not found"}), "application/json")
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
            self._send(200, json.dumps({"profile": profile, "portfolio_html": render_portfolio(profile)}),
                       "application/json")
        except Exception as exc:  # friendly error, never a stack trace to the user
            self._send(400, json.dumps({"error": str(exc)}), "application/json")

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Resume -> Portfolio running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
