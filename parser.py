"""Resume text -> structured profile. Heuristic, no invented data."""
import re

SECTION_ALIASES = {
    "about": ["summary", "profile", "about", "objective", "professional summary"],
    "education": ["education", "academic background", "qualifications"],
    "experience": ["experience", "work experience", "internships", "internship experience", "employment", "professional experience"],
    "skills": ["skills", "technical skills", "technologies", "core competencies"],
    "projects": ["projects", "personal projects", "featured projects", "academic projects", "key projects"],
    "certifications": ["certifications", "achievements", "certifications and achievements", "awards", "accomplishments"],
}
KNOWN_SKILLS = ["Python","JavaScript","TypeScript","React","Next.js","Node.js","Flask","Django","Java","C++","C","SQL","MySQL","PostgreSQL","MongoDB","Redis","HTML","CSS","Tailwind","Redux","Git","GitHub","Docker","Kubernetes","AWS","Azure","GCP","TensorFlow","PyTorch","scikit-learn","Pandas","NumPy","OpenCV","REST API","GraphQL","Linux","Angular","Vue","Express","Firebase","Supabase"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(\+?\d[\d\s-]{8,}\d)")
URL = re.compile(r"https?://[^\s)]+|(?:www\.)?[a-z0-9-]+\.(?:com|io|dev|in)/[^\s)]*", re.I)

def _heading(line):
    key = re.sub(r"[^a-z ]", "", line.strip().lower()).strip()
    key = re.sub(r"\s+", " ", key)
    for section, aliases in SECTION_ALIASES.items():
        if key in aliases:
            return section
    return None

def _inline_heading(line):
    """'Technical Skills: React, Python' -> (section, rest)."""
    if ":" not in line:
        return None, ""
    head, rest = line.split(":", 1)
    sec = _heading(head)
    return (sec, rest.strip()) if sec else (None, "")

def split_sections(text):
    sections = {k: [] for k in SECTION_ALIASES}
    current = None
    preamble = []
    for raw in text.splitlines():
        line = raw.strip(" \t•·-")
        if not line:
            continue
        head = _heading(line)
        if head:
            current = head
            continue
        sec, rest = _inline_heading(line)
        if sec:
            current = sec
            if rest:
                sections[current].append(rest)
            continue
        (sections[current] if current else preamble).append(line)
    return preamble, sections

def parse_resume_text(text):
    text = text.replace("\r", "\n")
    preamble, sections = split_sections(text)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    name = ""
    headline = ""
    for line in preamble[:6]:
        if EMAIL.search(line) or PHONE.search(line) or "http" in line.lower():
            continue
        words = line.split()
        if (not name and 1 < len(words) <= 4 and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9.'-]*", w) for w in words)
                and not _heading(line)
                and line.lower() not in ("curriculum vitae", "resume", "cv")):
            name = line.title() if line.isupper() else line
        elif name and not headline and len(line) < 90:
            headline = line
            break
    email = (EMAIL.search(text) or [None])[0] if EMAIL.search(text) else ""
    phones = [p.strip() for p in PHONE.findall(text) if len(re.sub(r"\D","",p)) >= 10]
    links = []
    for u in URL.findall(text):
        u = u.rstrip(".,")
        if "@" not in u and u not in links:
            links.append(u if u.startswith("http") else "https://" + u)
    skill_text = " ".join(sections["skills"])
    skills = []
    for s in KNOWN_SKILLS:
        if re.search(r"(?<![A-Za-z+#])" + re.escape(s) + r"(?![A-Za-z+#])", skill_text if sections["skills"] else text, re.I):
            skills.append(s)
    if not skills and sections["skills"]:
        skills = [x.strip() for x in re.split(r"[,|•]", skill_text) if 1 < len(x.strip()) < 40][:24]
    def entries(key):
        return [l for l in sections[key] if len(l) > 2][:30]
    about = " ".join(sections["about"])[:900]
    if not headline:
        headline = "Software Developer" if skills else "Professional Portfolio"
    return {
        "name": name or "Your Name",
        "headline": headline,
        "about": about,
        "email": email or "",
        "phone": phones[0] if phones else "",
        "links": links[:12],
        "skills": skills[:24],
        "education": entries("education"),
        "experience": entries("experience"),
        "projects": entries("projects"),
        "certifications": entries("certifications"),
    }

def extract_pdf_text(data: bytes) -> str:
    from io import BytesIO
    from pypdf import PdfReader
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted:
        try:
            ok = reader.decrypt("")
        except Exception:
            ok = 0
        if not ok:
            raise ValueError("PDF is password protected; please upload an unlocked copy")
    if len(reader.pages) > 20:
        raise ValueError("PDF has too many pages (max 20); please upload a shorter resume")
    text = "\n".join((p.extract_text() or "") for p in reader.pages)
    # Clickable links (GitHub/LinkedIn/project repos) often exist only as
    # PDF annotations, not visible text - collect them too.
    ann = []
    for page in reader.pages:
        for ref in (page.get("/Annots") or []):
            try:
                act = ref.get_object().get("/A")
                uri = act.get("/URI") if act else None
            except Exception:
                uri = None
            if uri and uri.startswith("http") and uri not in ann:
                ann.append(uri)
    if ann:
        text += "\n" + "\n".join(ann)
    if len(text.strip()) < 40:
        raise ValueError("No readable text found. This looks like a scanned/image PDF; please upload a text-based PDF resume")
    return text
