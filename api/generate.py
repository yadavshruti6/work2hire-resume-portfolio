"""Vercel serverless entry: POST /api/generate (same logic as app.py).

Vercel maps api/generate.py to /api/generate automatically, so no
rewrite in vercel.json is needed (a rewrite to /api/generate.py made
the root app.py handler answer 404 "Not found").
"""
import gzip
import json
import os
import re
import time
import sys
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import extract_pdf_text, extract_docx_text, parse_resume_text
from portfolio import render_portfolio
from github_enrich import enrich as github_enrich
import base64

MAX_BYTES = 4 * 1024 * 1024  # Vercel serverless body limit is ~4.5 MB
COMBINED_MAX = int(4.3 * 1024 * 1024)  # resume + photo together
# Review-Profile re-render body: edited profile + the user's own photo
# data URI (<=1.5 MB binary -> ~2 MB base64) so edits never drop the photo.
RENDER_MAX = 3 * 1024 * 1024
SECURITY_HEADERS = (("X-Content-Type-Options", "nosniff"),
                    ("X-Frame-Options", "SAMEORIGIN"),
                    ("Referrer-Policy", "no-referrer"),
                    ("Permissions-Policy", "camera=(), microphone=(), geolocation=()"))

def encode_json(obj, accept_encoding=""):
    """JSON bytes, gzipped when the client accepts it and it is worth it.

    A generated portfolio is ~100 KB of HTML inside JSON; gzip takes it
    to roughly a quarter of that for a few milliseconds of CPU, which
    is the difference a phone on mobile data actually feels. Returns
    (bytes, content_encoding_or_None).
    """
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    if len(data) > 8192 and "gzip" in (accept_encoding or "").lower():
        return gzip.compress(data, 6), "gzip"
    return data, None


def warm_runtime():
    """Import the lazy heavy dependency during the warm-up ping.

    parser.extract_pdf_text imports pypdf on first use, so a GET ping
    that only returned {"status": "ok"} left that import (measured
    ~90-500 ms depending on CPU) inside the user's first upload.
    """
    try:
        import pypdf  # noqa: F401
    except Exception:
        pass


class UploadError(ValueError):
    """Client error with an HTTP status (400/413/415/422)."""
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


_BOUNDARY_RE = re.compile(r'boundary=(?:"([^"]+)"|([^;\s]+))', re.I)
_PARAM_RE = re.compile(r';\s*(name|filename)="((?:\\.|[^"\\])*)"', re.I)


def _fast_read_fields(content_type, body):
    """Boundary-scan multipart parse (the common browser FormData shape).

    Returns {field: (filename, bytes)} or None when the body is anything
    unusual (folded headers, transfer encodings, filename*, preamble),
    in which case the caller falls back to the stdlib email parser.
    The stdlib email parser cost ~2.5 ms per upload in header-registry
    work; this scan is proportional to a few bytes.find calls.
    """
    if not content_type or "multipart/form-data" not in content_type.lower():
        return None
    m = _BOUNDARY_RE.search(content_type)
    if not m:
        return None
    boundary = (m.group(1) or m.group(2) or "").strip()
    if not boundary or len(boundary) > 70 or "\r" in boundary or "\n" in boundary:
        return None
    delim = b"--" + boundary.encode("utf-8", "ignore")
    if not body.startswith(delim):
        return None
    fields = {}
    pos = len(delim)
    while True:
        if body[pos:pos + 2] == b"--":
            return fields
        if body[pos:pos + 2] != b"\r\n":
            return None
        head_end = body.find(b"\r\n\r\n", pos + 2)
        if head_end < 0:
            return None
        raw_head = body[pos + 2:head_end]
        if b"\r\n " in raw_head or b"\r\n\t" in raw_head:
            return None  # folded header -> email parser
        try:
            head = raw_head.decode("utf-8")
        except UnicodeDecodeError:
            head = raw_head.decode("latin-1")
        low = head.lower()
        if "filename*=" in low:
            return None
        if "content-transfer-encoding:" in low and not re.search(
                r"content-transfer-encoding:\s*(binary|7bit|8bit)\s*(\r\n|$)", low):
            return None
        disp = next((ln for ln in head.split("\r\n")
                     if ln.lower().startswith("content-disposition:")), "")
        params = {k.lower(): v.replace('\\"', '"').replace("\\\\", "\\")
                  for k, v in _PARAM_RE.findall(disp)}
        nxt = body.find(b"\r\n" + delim, head_end + 4)
        if nxt < 0:
            return None
        if params.get("name"):
            fields[params["name"]] = (params.get("filename", ""),
                                      body[head_end + 4:nxt])
        pos = nxt + 2 + len(delim)


def read_fields(content_type, body):
    """Return {field: (filename, bytes)} for all multipart fields."""
    fast = _fast_read_fields(content_type, body)
    if fast is not None:
        return fast
    headers = (f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n").encode()
    message = BytesParser(policy=policy.default).parsebytes(headers + body)
    if not message.is_multipart():
        raise UploadError("Please choose a PDF or DOCX resume", 400)
    fields = {}
    for part in message.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if name:
            fields[name] = (part.get_filename() or "",
                            part.get_payload(decode=True) or b"")
    return fields


def read_resume_upload(content_type, body):
    """Return (filename, bytes) for the 'resume' multipart field."""
    fields = read_fields(content_type, body)
    if "resume" not in fields or not fields["resume"][0]:
        raise UploadError("Please choose a PDF or DOCX resume", 400)
    return fields["resume"]


PHOTO_MAX = int(1.5 * 1024 * 1024)  # matches the browser check exactly


def _photo_data_uri(filename, data):
    """Validate optional profile photo by magic bytes; embed as data URI."""
    if not data:
        return ""
    if len(data) > PHOTO_MAX:
        raise UploadError("Photo too large (max 1.5 MB)", 413)
    mime = ("image/jpeg" if data[:3] == b"\xff\xd8\xff" else
            "image/png" if data[:8] == b"\x89PNG\r\n\x1a\n" else
            "image/webp" if data[:4] == b"RIFF" and data[8:12] == b"WEBP" else "")
    if not mime:
        raise UploadError("Photo must be a JPG, PNG or WebP image", 415)
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def generate(content_type, body):
    if len(body) > COMBINED_MAX + 65536:
        raise UploadError(
            "Resume and photo together are too large (max 4.3 MB combined). "
            "Please use a smaller photo or resume.", 413)
    fields = read_fields(content_type, body)
    if "resume" not in fields or not fields["resume"][0]:
        raise UploadError("Please choose a PDF or DOCX resume", 400)
    filename, data = fields["resume"]
    is_pdf = filename.lower().endswith(".pdf")
    is_docx = filename.lower().endswith(".docx")
    if not (is_pdf or is_docx):
        raise UploadError("Only PDF or DOCX resumes are supported", 415)
    if not data:
        raise UploadError("The uploaded file is empty", 400)
    if len(data) > MAX_BYTES:
        raise UploadError("File too large (max 4 MB)", 413)
    photo_bytes = fields.get("photo", ("", b""))[1]
    if len(data) + len(photo_bytes) > COMBINED_MAX:
        raise UploadError(
            "Resume and photo together are too large (max 4.3 MB combined). "
            "Please use a smaller photo or resume.", 413)
    if is_pdf and not data.startswith(b"%PDF"):
        raise UploadError("That file is not a valid PDF", 415)
    if is_docx and not data.startswith(b"PK"):
        raise UploadError("That file is not a valid DOCX", 415)
    started = time.perf_counter()
    try:
        text = extract_pdf_text(data) if is_pdf else extract_docx_text(data)
    except ValueError as exc:  # password / scanned / too many pages
        raise UploadError(str(exc), 422) from exc
    except ImportError as exc:  # server setup, not the user's file
        raise UploadError("The server is missing its PDF library. "
                          "Run pip install -r requirements.txt and try again.", 500) from exc
    except Exception as exc:  # corrupted file internals
        kind = "PDF" if is_pdf else "DOCX"
        raise UploadError(f"Could not read this {kind}; it may be corrupted", 422) from exc
    t_extract = time.perf_counter()
    profile = parse_resume_text(text)
    t_parse = time.perf_counter()
    if "photo" in fields:
        photo = _photo_data_uri(*fields["photo"])
        if photo:
            profile["photo"] = photo
    enhance = fields.get("enhance", ("", b""))[1].decode("utf-8", "ignore")
    if enhance.lower() in ("1", "true", "on", "yes"):
        github_url = fields.get("github_url", ("", b""))[1].decode("utf-8", "ignore").strip()[:200]
        try:
            profile["github_projects"] = github_enrich(profile.get("links", []), github_url)
        except Exception:
            profile["github_projects"] = []  # enrichment never breaks generation
    theme = fields.get("theme", ("", b"cream-gold"))[1].decode("utf-8", "ignore").strip()[:40]
    layout = fields.get("layout", ("", b"modern"))[1].decode("utf-8", "ignore").strip()[:20]
    html = render_portfolio(profile, theme=theme, layout=layout)
    # Keep the user's own photo in the returned profile so a later
    # Review-Profile edit can re-render without silently dropping it.
    # GitHub screenshots stay out (large); render_profile re-enriches.
    public = {k: v for k, v in profile.items() if k != "github_projects"}
    return {"profile": public, "portfolio_html": html,
            "timings_ms": {"extract": round((t_extract - started) * 1000, 1),
                           "parse": round((t_parse - t_extract) * 1000, 1),
                           "total": round((time.perf_counter() - started) * 1000, 1)},
            "processing_ms": round((time.perf_counter() - started) * 1000, 1)}


class handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data, encoding = encode_json(obj, self.headers.get("Accept-Encoding", ""))
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        if encoding:
            self.send_header("Content-Encoding", encoding)
            self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(data)))
        for _k, _v in SECURITY_HEADERS:
            self.send_header(_k, _v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        warm_runtime()  # the idle warm-up ping pays the pypdf import, not the upload
        self._send(200, {"status": "ok"})

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", "0")
        for _k, _v in SECURITY_HEADERS:
            self.send_header(_k, _v)
        self.end_headers()

    def do_POST(self):
        try:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise UploadError("Invalid upload request", 400)
            if length <= 0:
                raise UploadError("Please choose a PDF or DOCX resume", 400)
            if length > COMBINED_MAX + 65536:  # resume + optional photo
                raise UploadError(
                    "Resume and photo together are too large "
                    "(max 4.3 MB combined).", 413)
            body = self.rfile.read(length)
            self._send(200, generate(self.headers.get("Content-Type", ""), body))
        except UploadError as exc:
            self._send(exc.status, {"error": str(exc)})
        except Exception:  # never leak stack traces / internals
            self._send(500, {"error": "Something went wrong while generating your portfolio. Please try again."})


def _clean_str(v, cap=2000):
    return v.strip()[:cap] if isinstance(v, str) else ""

def _clean_list(v, cap=60, item_cap=600):
    out, seen = [], set()
    if not isinstance(v, list):
        return out
    for item in v[:cap]:
        if isinstance(item, dict):
            item = {k: _clean_str(val, item_cap) for k, val in item.items()
                    if k in ("title", "subtitle", "name", "description", "tech", "url", "repo", "live")
                    and isinstance(val, str)}
            if isinstance(item.get("details"), list):
                pass
            key = json.dumps(item, sort_keys=True).lower()
            if item and key not in seen:
                seen.add(key); out.append(item)
        elif isinstance(item, str) and item.strip():
            key = item.strip().lower()
            if key not in seen:
                seen.add(key); out.append(item.strip()[:item_cap])
    return out

def render_profile(body):
    """Re-render after Review-Profile edits. Stateless, sanitized, deduped."""
    if len(body) > RENDER_MAX:
        raise UploadError("Edited profile is too large", 413)
    try:
        data = json.loads(body or b"{}")
    except Exception:
        raise UploadError("Invalid profile data", 400)
    src = data.get("profile") if isinstance(data, dict) else None
    if not isinstance(src, dict) or not _clean_str(src.get("name"), 120):
        raise UploadError("A name is required", 400)
    from portfolio import _safe_url
    links = []
    for u in _clean_list(src.get("links"), 20, 300):
        safe = _safe_url(u if isinstance(u, str) else "")
        if safe and safe not in links:
            links.append(safe)
    profile = {
        "name": _clean_str(src.get("name"), 120),
        "headline": _clean_str(src.get("headline"), 200),
        "about": _clean_str(src.get("about"), 3000),
        "email": _clean_str(src.get("email"), 200),
        "phone": _clean_str(src.get("phone"), 40),
        "location": _clean_str(src.get("location"), 120),
        "skills": _clean_list(src.get("skills"), 120, 80),
        "experience": _clean_list(src.get("experience"), 30, 2000),
        "projects": _clean_list(src.get("projects"), 30, 2000),
        "education": _clean_list(src.get("education"), 20, 1000),
        "certifications": _clean_list(src.get("certifications"), 30, 1000),
        "links": links,
    }
    # preserve structured entry details from original parse when present
    for key in ("experience", "projects", "education", "certifications"):
        orig = src.get(key)
        if isinstance(orig, list):
            kept = []
            for item in orig[:30]:
                if isinstance(item, dict):
                    d = {k: _clean_str(v, 2000) for k, v in item.items()
                         if isinstance(v, str) and k in ("title","subtitle","name","description","tech","url","repo","live")}
                    det = item.get("details")
                    if isinstance(det, list):
                        d["details"] = _clean_list(det, 20, 1000)
                    if d:
                        kept.append(d)
                elif isinstance(item, str) and item.strip():
                    kept.append(item.strip()[:2000])
            # dedupe preserving order
            seen, ded = set(), []
            for it in kept:
                k = json.dumps(it, sort_keys=True).lower() if isinstance(it, dict) else it.lower()
                if k not in seen:
                    seen.add(k); ded.append(it)
            profile[key] = ded
    if isinstance(src.get("skill_groups"), dict):
        profile["skill_groups"] = { _clean_str(k, 60): _clean_list(v, 60, 80)
            for k, v in list(src["skill_groups"].items())[:12] if _clean_str(k, 60)}
        # keep flat skills in sync with edited groups if skills not edited
    # Preserve the uploaded photo across edits, strictly validated:
    # data URI only, base64 must decode, size and magic bytes must match
    # the declared type. Anything else is dropped, never rendered.
    photo = src.get("photo")
    if isinstance(photo, str):
        m = re.fullmatch(r"data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)", photo)
        if m:
            try:
                raw = base64.b64decode(m.group(2), validate=True)
            except Exception:
                raw = b""
            magic_ok = (raw[:8] == b"\x89PNG\r\n\x1a\n" if m.group(1) == "png" else
                        raw[:3] == b"\xff\xd8\xff" if m.group(1) == "jpeg" else
                        raw[:4] == b"RIFF" and raw[8:12] == b"WEBP")
            if raw and len(raw) <= PHOTO_MAX and magic_ok:
                profile["photo"] = photo
    # Re-run GitHub enrichment when it was on, so screenshots survive
    # edits without shipping megabytes of data URIs back and forth.
    if _clean_str(data.get("enhance"), 10).lower() in ("1", "true", "on", "yes"):
        try:
            profile["github_projects"] = github_enrich(
                links, _clean_str(data.get("github_url"), 200))
        except Exception:
            profile["github_projects"] = []
    theme = _clean_str(data.get("theme"), 40) or "cream-gold"
    layout = _clean_str(data.get("layout"), 20) or "modern"
    html = render_portfolio(profile, theme=theme, layout=layout)
    public = {k: v for k, v in profile.items() if k != "github_projects"}
    return {"profile": public, "portfolio_html": html}
