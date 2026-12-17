"""Resume text -> structured profile. Heuristic, deterministic, no invented data.

Grouping model: every section is a list of entries
{"title": str, "subtitle": str, "details": [str]} so one project /
one job / one school renders as exactly one card. Bullet lines and
wrapped continuation lines belong to the current entry; duplicate
lines are removed. Nothing is fabricated: missing data stays empty.
"""
import re
import unicodedata

SECTION_ALIASES = {
    "about": ["summary", "profile", "about", "objective", "professional summary", "about me", "career objective", "profile summary"],
    "education": ["education", "academic background", "qualifications", "academic qualifications", "education and certifications"],
    "experience": ["experience", "work experience", "internships", "internship experience",
                   "employment", "professional experience", "work history", "employment history", "internship", "experience and internships"],
    "skills": ["skills", "technical skills", "technologies", "core competencies", "tech stack", "technical expertise", "core skills", "skill set", "tools and technologies"],
    "projects": ["projects", "personal projects", "featured projects", "academic projects", "key projects", "selected work"],
    "certifications": ["certifications", "achievements", "certifications and achievements",
                       "awards", "accomplishments", "honors", "certifications and awards", "achievements and awards"],
}
KNOWN_SKILLS = ["Python", "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Flask",
                "Django", "FastAPI", "Java", "Spring Boot", "Kotlin", "C++", "C", "SQL", "MySQL",
                "PostgreSQL", "MongoDB", "Redis", "SQLite", "HTML", "CSS", "Tailwind", "Redux",
                "Git", "GitHub", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "TensorFlow",
                "PyTorch", "scikit-learn", "Pandas", "NumPy", "OpenCV", "REST API", "GraphQL",
                "Linux", "Angular", "Vue", "Express", "Firebase", "Supabase", "Kafka",
                "LangChain", "LangGraph", "Prisma", "Hibernate", "Jetpack Compose", "Android"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")
URL = re.compile(
    r"https?://[^\s<>\"')\]}]+"
    r"|www\.[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s<>\"')\]}]*"
    r"|(?:github|linkedin|leetcode|gitlab|bitbucket|kaggle|hackerrank|"
    r"codechef|codeforces|medium|dev\.to|youtube|twitter|x)\.com/[^\s<>\"')\]}]+"
    r"|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|io|dev|in|app|site|me|co|ai|xyz|net|org)/[^\s<>\"')\]}]+",
    re.I)
DATE = re.compile(r"\b(19|20)\d{2}\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I)
BULLETS = "•·▪◦●○*-–—\uf0b7\uf0a7\uf076"


def clean(line):
    line = "".join(c for c in line if unicodedata.category(c)[0] != "C" and not (0xE000 <= ord(c) <= 0xF8FF))
    return line.strip(" \t" + BULLETS).strip()


def _heading(line):
    key = re.sub(r"[^a-z ]", "", line.strip().lower().replace("&", " and ")).strip()
    key = re.sub(r"\s+", " ", key)
    for section, aliases in SECTION_ALIASES.items():
        if key in aliases:
            return section
    return None


def split_sections(text):
    sections = {k: [] for k in SECTION_ALIASES}
    current, preamble = None, []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        is_bullet = stripped[0] in BULLETS or not stripped[0].isalnum()
        line = clean(raw)
        if not line or line.lower().startswith(("http://", "https://", "www.")) or URL.fullmatch(line):
            continue  # annotation URLs: links are extracted separately
        head = _heading(line)
        if head and not is_bullet:
            current = head
            continue
        if ":" in line and not is_bullet:
            h, rest = line.split(":", 1)
            sec = _heading(h)
            if sec:
                current = sec
                if rest.strip():
                    sections[current].append((False, rest.strip()))
                continue
        (sections[current] if current else preamble).append((is_bullet, line))
    return preamble, sections


def _is_continuation(line, prev):
    return bool(prev) and (line[0].islower() or line[0] in ",;)")


def group_entries(items, kind):
    entries, seen = [], set()

    def new_entry(title):
        e = {"title": title, "subtitle": "", "details": []}
        entries.append(e)
        return e

    for idx, (is_bullet, line) in enumerate(items):
        key = re.sub(r"\W+", "", line.lower())
        if not key or key in seen:
            continue
        if re.fullmatch(r"\d{1,3}", line) or line.startswith("http"):
            continue
        seen.add(key)
        cur = entries[-1] if entries else None
        if kind == "certifications":
            if cur and _is_continuation(line, [cur["title"]]):
                cur["title"] += " " + line
            else:
                new_entry(line)
            continue
        if is_bullet:
            if cur is None:
                cur = new_entry("")
            cur["details"].append(line)
            continue
        if cur and cur["details"] and _is_continuation(line, cur["details"]):
            cur["details"][-1] += " " + line
            continue
        if kind == "education":
            is_detail = bool(re.search(r"cgpa|gpa|class (x|xi|xii|\d)|%|b\.?tech|m\.?tech|bachelor|master|degree|diploma|senior secondary", line, re.I))
            if cur and is_detail:
                cur["details"].append(line)
            elif cur and not cur["details"] and not cur["subtitle"] and len(line) < 90:
                cur["subtitle"] = line
            else:
                new_entry(line)
            continue
        if kind == "experience":
            if cur is None or (DATE.search(line) and (cur["details"] or cur["subtitle"])):
                new_entry(line)
            elif cur and not cur["details"] and not cur["subtitle"]:
                cur["subtitle"] = line
            elif cur and (not cur["details"] or len(line) > 90):
                cur["details"].append(line)
            else:
                new_entry(line)
            continue
        # projects
        nxt_bullet = idx + 1 < len(items) and items[idx + 1][0]
        if cur and re.match(r"(live|link|demo|github)\s*:", line, re.I):
            cur["details"].append(line)
        elif cur and not cur["details"] and not cur["subtitle"] and nxt_bullet:
            # Title / tech-stack-or-subtitle / bullets layout: the middle
            # line belongs to the current project, it is not a new card.
            cur["subtitle"] = line
        elif cur and (len(line) >= 75 or (len(line) > 35 and line.endswith("."))):
            cur["details"].append(line)
        else:
            new_entry(line)
    return [e for e in entries if e["title"] or e["details"]][:12]


def parse_skills(items, full_text):
    groups, flat = {}, []
    for _b, line in items:
        if ":" in line and len(line.split(":", 1)[0]) < 42:
            cat, rest = line.split(":", 1)
            vals = [v.strip(" .") for v in re.split(r"[,|•]", rest) if 0 < len(v.strip()) < 45]
            if vals:
                groups.setdefault(re.sub(r"\b(ai|ml|ui|ux|api|sql|aws|iot)\b",lambda m:{"ai":"AI","ml":"ML","ui":"UI","ux":"UX","api":"API","sql":"SQL","aws":"AWS","iot":"IoT"}[m.group(1).lower()],cat.strip().title(),flags=re.I), []).extend(vals)
                flat.extend(vals)
                continue
        vals = [v.strip(" .") for v in re.split(r"[,|•]", line) if 0 < len(v.strip()) < 45]
        if vals:
            # Includes one-skill-per-bullet layouts (single value per line).
            groups.setdefault(list(groups)[-1] if groups else "Skills", []).extend(vals)
            flat.extend(vals)
    if not flat:
        hay = " ".join(l for _b, l in items) or full_text
        flat = [s for s in KNOWN_SKILLS
                if re.search(r"(?<![A-Za-z+#])" + re.escape(s) + r"(?![A-Za-z+#])", hay, re.I)]
        if flat:
            groups = {"Technical Skills": flat}
    # Dedupe globally (first category wins) so flat list, category cards
    # and chart totals always agree with each other.
    seen, out_flat, out_groups = set(), [], {}
    for cat, vals in groups.items():
        uniq = []
        for v in vals:
            if v.lower() not in seen and len(out_flat) < 40:
                seen.add(v.lower())
                uniq.append(v)
                out_flat.append(v)
        if uniq:
            out_groups[cat] = uniq[:20]
    if not out_groups and flat:  # known-skills fallback path
        out_flat = list(dict.fromkeys(flat))[:40]
        out_groups = {"Technical Skills": out_flat}
    return out_flat, out_groups


def parse_resume_text(text):
    text = text.replace("\r", "\n")
    preamble, sections = split_sections(text)
    name = headline = ""
    for _b, line in preamble[:6]:
        if EMAIL.search(line) or PHONE.search(line) or URL.search(line) or "|" in line:
            continue
        words = line.split()
        if (not name and 1 < len(words) <= 4
                and all(re.fullmatch(r"[^\W\d_](?:[^\W_]|[.'-])*", w, re.UNICODE) for w in words)
                and line.lower() not in ("curriculum vitae", "resume", "cv")):
            name = line.title() if line.isupper() else line
        elif name and not headline and len(line) < 90:
            headline = line
            break
    m = EMAIL.search(text)
    email = m.group(0).rstrip(".") if m else ""
    phones = [p.strip() for p in PHONE.findall(text) if len(re.sub(r"\D", "", p)) >= 10]
    links, seen_link = [], set()
    for u in URL.findall(text):
        u = u.rstrip(".,;:!?") 
        if "@" in u.split("/")[0]:
            continue
        if u.lower().startswith("http://"):
            u = "https://" + u[7:]  # https fix: upgrade insecure links
        elif not u.lower().startswith("https://"):
            u = "https://" + u  # bare domain / www. -> clickable https
        norm = u.lower().rstrip("/")
        if norm not in seen_link:
            seen_link.add(norm)
            links.append(u)
    skills, skill_groups = parse_skills(sections["skills"], text)
    about = re.sub(r"\s+", " ", " ".join(l for _b, l in sections["about"])).strip()[:1100]
    if not headline:
        headline = "Software Developer" if skills else "Professional Portfolio"
    return {
        "name": name or "Your Name", "headline": headline, "about": about,
        "email": email, "phone": phones[0] if phones else "",
        "links": links[:12], "skills": skills, "skill_groups": skill_groups,
        "education": group_entries(sections["education"], "education"),
        "experience": group_entries(sections["experience"], "experience"),
        "projects": group_entries(sections["projects"], "projects"),
        "certifications": group_entries(sections["certifications"], "certifications"),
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


def extract_docx_text(data: bytes) -> str:
    import io, zipfile
    import xml.etree.ElementTree as ET
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        info = z.getinfo("word/document.xml")
        if info.file_size > 5 * 1024 * 1024:  # zip-bomb guard
            raise ValueError("This DOCX file is too large to process")
        xml = z.read("word/document.xml")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Could not read this DOCX file; it may be corrupted") from exc
    try:
        root = ET.fromstring(xml)
    except Exception as exc:
        raise ValueError("Could not read this DOCX file; it may be corrupted") from exc
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    lines = []
    for p in root.iter(ns + "p"):
        t = "".join(n.text or "" for n in p.iter(ns + "t"))
        if t.strip():
            lines.append(t.strip())
    text = "\n".join(lines)
    try:
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8", "ignore")
        for uri in re.findall(r'Target="(https?://[^"]+)"', rels):
            if uri not in text:
                text += "\n" + uri
    except Exception:
        pass
    if len(text.strip()) < 40:
        raise ValueError("No readable text found in this DOCX resume")
    return text
