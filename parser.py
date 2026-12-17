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
    "about": ["summary", "profile", "about", "objective", "professional summary", "about me", "career objective", "profile summary", "professional profile", "summary of qualifications", "qualifications summary", "experience summary", "career summary", "personal statement", "introduction"],
    "education": ["education", "academic background", "qualifications", "academic qualifications", "education and certifications", "education and training", "academic history", "educational background", "education and achievements"],
    "experience": ["experience", "work experience", "internships", "internship experience",
                   "employment", "professional experience", "work history", "employment history", "internship", "experience and internships", "relevant experience", "career history", "professional journey", "work experience and projects", "internships and projects", "experience and projects"],
    "skills": ["skills", "technical skills", "technologies", "core competencies", "tech stack", "technical expertise", "core skills", "skill set", "tools and technologies", "technical proficiency", "areas of expertise", "key skills", "software skills", "programming skills", "skills and tools", "technical stack", "core technical skills", "development tools", "languages and frameworks", "frameworks", "databases", "tools"],
    "projects": ["projects", "personal projects", "featured projects", "academic projects", "key projects", "selected work", "project experience", "my projects", "selected projects", "project work"],
    "certifications": ["certifications", "achievements", "certifications and achievements",
                       "awards", "accomplishments", "honors", "certifications and awards", "achievements and awards", "certifications and licenses", "honors and awards", "honours and awards", "awards and achievements"],
}
# Real resume headings that are not portfolio sections. Without this list
# their lines leak into whatever section came before them: "Languages /
# English / Hindi" became skills, and "References / Available on request"
# became project cards. They end the current section and are dropped.
STOP_HEADINGS = {
    "contact", "contact information", "contact details", "personal details",
    "personal information", "languages", "language", "interests", "hobbies",
    "hobbies and interests", "references", "declaration", "additional information",
    "other information", "volunteering", "volunteer experience", "extracurricular",
    "extracurricular activities", "co curricular activities", "publications",
    "research", "positions of responsibility", "leadership", "strengths",
    "soft skills", "availability", "notice period", "social links", "links",
    "online profiles", "passport", "date of birth",
}
KNOWN_SKILLS = ["Python", "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Flask",
                "Django", "FastAPI", "Java", "Spring Boot", "Kotlin", "C++", "C", "SQL", "MySQL",
                "PostgreSQL", "MongoDB", "Redis", "SQLite", "HTML", "CSS", "Tailwind", "Redux",
                "Git", "GitHub", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "TensorFlow",
                "PyTorch", "scikit-learn", "Pandas", "NumPy", "OpenCV", "REST API", "GraphQL",
                "Linux", "Angular", "Vue", "Express", "Firebase", "Supabase", "Kafka",
                "LangChain", "LangGraph", "Prisma", "Hibernate", "Jetpack Compose", "Android"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(\+?\(?\d[\d\s().-]{8,}\d)")
URL = re.compile(
    r"https?://[^\s<>\"')\]}]+"
    r"|www\.[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s<>\"')\]}]*"
    r"|dev\.to/[^\s<>\"')\]}]+"
    r"|(?:github|linkedin|leetcode|gitlab|bitbucket|kaggle|hackerrank|"
    r"codechef|codeforces|medium|youtube|twitter|x)\.com/[^\s<>\"')\]}]+"
    r"|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|io|dev|in|app|site|me|co|ai|xyz|net|org)/[^\s<>\"')\]}]+",
    re.I)
DATE = re.compile(r"\b(19|20)\d{2}\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I)
BULLETS = "•·▪◦●○*-–—\uf0b7\uf0a7\uf076"


def clean(line):
    line = "".join(c for c in line if unicodedata.category(c)[0] != "C" and not (0xE000 <= ord(c) <= 0xF8FF))
    return line.strip(" \t" + BULLETS).strip()


def _despace(line):
    # Letter-spaced templates (Canva and friends) extract as
    # "S K I L L S" / "A S H A  R A O": single letters separated by
    # spaces, words by wider gaps. Without this the whole resume
    # lost its sections and "Python, React" became the location.
    toks = line.split()
    if len(toks) < 4 or sum(len(t) == 1 and t.isalpha() for t in toks) < len(toks) * 0.7:
        return line
    return " ".join(c.replace(" ", "") for c in re.split(r"\s{2,}", line.strip()) if c.strip())


def _heading_key(line):
    key = re.sub(r"[^a-z ]", "", line.strip().lower().replace("&", " and ")).strip()
    return re.sub(r"\s+", " ", key)


def _heading(line):
    key = _heading_key(line)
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
        line = _despace(clean(raw))
        if re.fullmatch(r"(?:page\s+)?\d{1,3}\s*(?:of|/)\s*\d{1,3}|page\s+\d{1,3}|[-–—]\s*\d{1,3}\s*[-–—]", line, re.I):
            continue  # "Page 1 of 2" footers became skills and project cards
        if not line or line.lower().startswith(("http://", "https://", "www.")) or URL.fullmatch(line):
            continue  # annotation URLs: links are extracted separately
        head = _heading(line)
        # A line that is exactly a known heading is a heading even when the
        # template decorates it ("|| Projects ||", "— SKILLS —"), which the
        # bullet test alone would mistake for a list item.
        if head and (not is_bullet or len(_heading_key(line).split()) <= 4):
            current = head
            continue
        if _heading_key(line) in STOP_HEADINGS and len(line) < 45:
            current = "ignore"
            continue
        if ":" in line and not is_bullet:
            h, rest = line.split(":", 1)
            sec = _heading(h)
            if sec:
                current = sec
                if rest.strip():
                    sections[current].append((False, rest.strip()))
                continue
        if current == "ignore":
            continue
        (sections[current] if current else preamble).append((is_bullet, line))
    return preamble, sections


def _is_continuation(line, prev):
    return bool(prev) and (line[0].islower() or line[0] in ",;)")


_DATE_ONLY = re.compile(
    r"^(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*)?"
    r"(?:19|20)\d{2}(?:\s*(?:[-–—]|to)\s*"
    r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s*)?"
    r"(?:(?:19|20)\d{2}|present|current|now|ongoing))?$"
    r"|^(?:19|20)\d{2}\s*(?:[-–—]|to)\s*(?:present|current|now)$", re.I)


def group_entries(items, kind):
    entries, seen = [], set()
    pending_date = ""  # date-first layouts: the date waits for its entry

    def new_entry(title):
        nonlocal pending_date
        e = {"title": title, "subtitle": pending_date, "details": []}
        pending_date = ""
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
        if kind in ("experience", "projects", "education") and _DATE_ONLY.match(line):
            # A bare date range is never a job, project or school. Role /
            # company / date stacked on three lines used to make the date a
            # separate card and steal the bullets from the real entry.
            if cur and not cur["details"]:
                cur["subtitle"] = f"{cur['subtitle']} · {line}" if cur["subtitle"] else line
            elif cur and line not in cur["subtitle"]:
                pending_date = line
            else:
                pending_date = line
            continue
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
            if cur is None and re.fullmatch(r"(?:cgpa|gpa|percentage|score|grade)\b[^,]{0,24}", line, re.I):
                pending_date = line  # score above the school is not the school
                continue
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
        elif cur and cur["details"] and nxt_bullet and not line.endswith(".") and len(line) <= 140:
            # A non-bullet line right before bullets, after the current
            # project already has bullets, is the next project's title --
            # even when a long tech stack pushes it past the length rule
            # below ("CraveRoute — Java 21, Spring Boot, Spring AI, ..."
            # is 80 chars, so it used to be swallowed as a detail of the
            # previous project, and its GitHub repo then rendered as an
            # empty card). Description paragraphs end with a full stop,
            # so they still fall through to details.
            new_entry(line)
        elif cur and (len(line) >= 75 or (len(line) > 35 and line.endswith("."))):
            cur["details"].append(line)
        else:
            new_entry(line)
    return [e for e in entries if e["title"] or e["details"]][:12]


def _skill_value(v):
    v = re.sub(r"[★☆*]+", "", v).strip()
    # "Python (Advanced)", "React - Intermediate", "SQL 4/5", "Docker 80%"
    # are one skill each; keeping the level also defeated dedupe, so
    # Python appeared twice. Only known level words are stripped.
    v = re.sub(r"\s*\((?:advanced|intermediate|beginner|proficient|expert|basic|fluent|native|working knowledge)\)\s*$", "", v, flags=re.I)
    v = re.sub(r"\s*[-–—:]\s*(?:advanced|intermediate|beginner|proficient|expert|basic|fluent|native)\s*$", "", v, flags=re.I)
    v = re.sub(r"\s+(?:\d(?:\.\d)?\s*/\s*\d|\d{1,3}%)\s*$", "", v).strip()
    v = v.rstrip(".")  # "Vue.js." at the end of a line is Vue.js
    # A leading dot is punctuation everywhere except ".NET", which a
    # plain strip(" .") used to turn into "NET".
    return v if re.match(r"\.NET\b", v, re.I) else v.lstrip(". ").strip()


def parse_skills(items, full_text):
    groups, flat = {}, []
    for _b, line in items:
        if ":" in line and len(line.split(":", 1)[0]) < 42:
            cat, rest = line.split(":", 1)
            vals = [_skill_value(v) for v in re.split(r"[,|•;]|\s+/\s+", rest) if 0 < len(v.strip()) < 45]
            if vals:
                groups.setdefault(re.sub(r"\b(ai|ml|ui|ux|api|sql|aws|iot|devops|ios|macos)\b",lambda m:{"ai":"AI","ml":"ML","ui":"UI","ux":"UX","api":"API","sql":"SQL","aws":"AWS","iot":"IoT","devops":"DevOps","ios":"iOS","macos":"macOS"}[m.group(1).lower()],cat.strip().title(),flags=re.I), []).extend(vals)
                flat.extend(vals)
                continue
        vals = [_skill_value(v) for v in re.split(r"[,|•;]|\s+/\s+", line) if 0 < len(v.strip()) < 45]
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
    _ROLE = re.compile(r"develop|engineer|analyst|designer|scientist|intern|manager|"
                       r"architect|consultant|specialist|student|graduate|programmer|"
                       r"full.?stack|front.?end|back.?end|software|data|devops|sde\b", re.I)
    _ROLE_WORD = re.compile(
        r"\b(?:develop\w*|engineer\w*|analyst|designer|scientist|intern|manager|"
        r"architect|consultant|specialist|student|graduate|programmer|software|"
        r"data|devops|sde|fullstack|frontend|backend)\b|full.?stack|front.?end|back.?end", re.I)
    _NOT_NAME = {"curriculum vitae", "resume", "cv", "portfolio", "linkedin",
                 "github", "leetcode", "contact", "profile", "objective"}

    def _name_candidate(seg, allow_single):
        # "Asha Rao, B.Tech" - the credential is not part of the name.
        seg = re.sub(r",\s*(?:b\.?tech|m\.?tech|b\.?e|m\.?s|b\.?s|ph\.?d|mba|bca|mca)\.?$",
                     "", seg.strip(), flags=re.I)
        words = seg.split()
        if (not words or len(words) > 6 or (len(words) == 1 and not allow_single)
                or seg.lower() in _NOT_NAME or _ROLE_WORD.search(seg)
                or all(w.lower().strip(".") in _NOT_NAME for w in words)
                or not all(re.fullmatch(r"[^\W\d_](?:[^\W_]|[.'-])*", w, re.UNICODE)
                           for w in words)):
            return ""
        if len(words) == 1 and (len(seg) < 2 or not seg[0].isupper()):
            return ""
        if seg.isupper():
            seg = re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), seg.title())
        return seg

    def _headline_case(h):
        if h.isupper():
            h = re.sub(r"\b(ai|ml|ui|ux|api|iot|ece|sde|qa|devops)\b",
                       lambda m: {"iot": "IoT", "devops": "DevOps"}.get(
                           m.group(1).lower(), m.group(1).upper()),
                       h.title(), flags=re.I)
        return h

    role_hint = ""
    for _b, line in preamble[:8]:
        if not name:
            # The name often shares its line with the contact strip or
            # the role ("Asha Rao | asha@x.com | +91...", "Asha Rao -
            # Software Engineer"). Skipping any line that held an email
            # meant the next line, the job title, became the person's
            # name. Test each segment instead, with contact tokens
            # removed; a lone word only counts when it is the whole
            # line, so "Kota | asha@x.com" cannot become a person.
            segments = re.split(r"[|•·]", line)
            for seg in segments:
                parts = re.split(r"\s+[-–—]\s+", seg.strip(), maxsplit=1)
                cand = PHONE.sub(" ", EMAIL.sub(" ", URL.sub(" ", parts[0])))
                cand = re.sub(r"\s+", " ", cand).strip(" ,;-")
                found = _name_candidate(cand, len(segments) == 1 and len(parts) == 1
                                        and cand == line.strip())
                if found:
                    name = found
                    rest = parts[1:] + [x for x in segments if x is not seg]
                    for other in rest:
                        other = other.strip()
                        if (_ROLE.search(other) and len(other) < 90
                                and not (EMAIL.search(other) or URL.search(other))):
                            role_hint = other
                            break
                    break
            if name and role_hint:
                headline = _headline_case(role_hint)
                break
            if not name and not role_hint:
                for seg in segments:
                    seg = seg.strip()
                    if (_ROLE.search(seg) and len(seg) < 90
                            and not (EMAIL.search(seg) or URL.search(seg))):
                        role_hint = seg
                        break
            continue
        if EMAIL.search(line) or PHONE.search(line) or URL.search(line):
            continue
        if not headline and len(line) < 90:
            # "Kota, Rajasthan" under the name is a location, not a job
            # title; keep looking for a line that reads like a role.
            if re.fullmatch(r"[^\W\d_][\w .'-]+,\s*[^\W\d_][\w .'-]+(?:\s+\d{3,6})?",
                            line, re.UNICODE) and not _ROLE.search(line):
                continue
            headline = _headline_case(line)
            break
    if not headline and role_hint:
        headline = _headline_case(role_hint)
    m = EMAIL.search(text)
    email = m.group(0).rstrip(".") if m else ""
    def _phone_score(cand, line):
        digits = re.sub(r"\D", "", cand)
        if not 10 <= len(digits) <= 15:
            return -1
        score = 0
        if cand.strip().startswith("+"):
            score += 4
        if re.search(r"phone|mobile|tel\b|contact|whatsapp", line, re.I):
            score += 4
        if re.search(r"[\s().-]", cand.strip()):
            score += 2  # people format phone numbers; ids run together
        if len(line.split()) <= 6:
            score += 2  # contact strips are short
        # Word boundaries matter: a contact strip ending in "LeetCode"
        # is not a "code", and "GitHub" is not an id. Without them the
        # penalty cancelled the phone's positive signals exactly, so
        # resumes that list LeetCode next to the number lost the phone.
        if re.search(r"\b(?:tickets?|orders?|id|roll|enrol\w*|pin|code|salary|ctc)\b",
                     line, re.I):
            score -= 6
        return score

    _cands = []
    for _ln in text.splitlines():
        for _c in PHONE.findall(_ln):
            _sc = _phone_score(_c.strip(), _ln)
            if _sc >= 0:
                _cands.append((_sc, _c.strip()))
    # A bare 10-digit number inside a sentence ("worked 1234567890
    # tickets") is not a phone number, so require some positive signal
    # when nothing better exists.
    phones = [c for sc, c in sorted(_cands, key=lambda t: -t[0]) if sc > 0]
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
    # Location: only from the preamble (name/contact area), only a
    # "City, Region" shaped segment of a contact strip or its own line.
    # The renderer and Review-Profile editor already support the field,
    # but the parser never filled it, so the pin never appeared from an
    # upload. Conservative on purpose: a missing pin beats a wrong city.
    location = ""
    _NOT_PLACE = re.compile(
        r"develop|engineer|analyst|designer|scientist|intern|manager|software|"
        r"b\.?tech|m\.?tech|bachelor|master|university|institute|college|school|"
        r"linkedin|github|leetcode|portfolio|resume|india\s+institute", re.I)
    for _b, line in preamble[:8]:
        for seg in re.split(r"[|•·]", line.replace("\xa0", " ")):
            seg = seg.strip(" \t,-")
            if (re.fullmatch(r"[^\W\d_][\w .'-]{1,30},\s*[^\W\d_][\w .'-]{1,30}(?:\s+\d{3,6})?", seg, re.UNICODE) and seg[0].isupper()
                    and not _NOT_PLACE.search(seg) and not EMAIL.search(seg)
                    and len(seg.split()) <= 6 and seg != name
                    and not any(x.strip().lower() in {k.lower() for k in KNOWN_SKILLS}
                                for x in seg.split(","))):
                location = re.sub(r"\s+", " ", seg)
                break
        if location:
            break
    skills, skill_groups = parse_skills(sections["skills"], text)
    about = re.sub(r"\s+", " ", " ".join(l for _b, l in sections["about"])).strip()
    if not about:
        # Many resumes put the intro paragraph straight under the
        # contact strip with no Summary heading at all.
        for _b, line in preamble:
            if (len(line) >= 90 and " " in line and not EMAIL.search(line)
                    and not URL.search(line) and line.count("|") < 2):
                about = line
                break
    if len(about) > 1100:
        cut = about[:1100]
        about = (cut[:cut.rfind(". ") + 1] if ". " in cut[700:]
                 else cut[:cut.rfind(" ")].rstrip(",;:") + "…")
    if not headline:
        headline = "Software Developer" if skills else "Professional Portfolio"
    return {
        "name": name or "Your Name", "headline": headline, "about": about,
        "email": email, "phone": phones[0] if phones else "",
        "location": location,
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
        # Walk the paragraph in document order. Joining only the <w:t>
        # runs glued words together wherever Word had put a tab or a
        # line break ("Karnatakaasha@example.com", "SUMMARYBuilds..."),
        # which lost the email and the whole summary section.
        chunks = []
        for n in p.iter():
            if n.tag == ns + "t":
                chunks.append(n.text or "")
            elif n.tag == ns + "tab":
                chunks.append(" | ")
            elif n.tag in (ns + "br", ns + "cr"):
                chunks.append("\n")
        # Word bullets are numbering, not a glyph in the text, so
        # without this every short bullet looked like a new project
        # and got its own empty card.
        numbered = p.find(f"{ns}pPr/{ns}numPr") is not None
        for i, t in enumerate("".join(chunks).split("\n")):
            t = t.strip(" |")
            if t:
                lines.append(("• " if numbered and i == 0 else "") + t)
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
