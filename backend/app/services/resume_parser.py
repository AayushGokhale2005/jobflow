
"""Extract structured resume fields from PDF/DOCX text."""
from __future__ import annotations
import io
import re
from typing import Any, Dict, List

TECH_VOCAB = {
    "python", "javascript", "typescript", "react", "next.js", "node", "nodejs",
    "fastapi", "django", "flask", "java", "kotlin", "go", "golang", "rust",
    "sql", "postgresql", "mysql", "mongodb", "redis", "aws", "gcp", "azure",
    "docker", "kubernetes", "k8s", "terraform", "graphql", "rest", "celery",
    "spark", "pytorch", "tensorflow", "pandas", "numpy", "linux", "git",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")
DATE_RE = re.compile(r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})", re.I)

SECTION_HEADERS = {
    "experience": re.compile(r"^(work\s+)?experience|employment|work history$", re.I),
    "education": re.compile(r"^education|academic$", re.I),
    "skills": re.compile(r"^skills|technical skills|technologies$", re.I),
    "projects": re.compile(r"^projects|selected projects$", re.I),
}

def extract_text_from_pdf(data: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)

def extract_text_from_docx(data: bytes) -> str:
    from docx import Document
    doc = Document(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs if p.text)

def _split_sections(text: str) -> Dict[str, str]:
    lines = [ln.strip() for ln in text.splitlines()]
    sections: Dict[str, List[str]] = {"summary": []}
    current = "summary"
    for line in lines:
        matched = None
        for name, pattern in SECTION_HEADERS.items():
            if pattern.match(line.strip(" :")):
                matched = name
                break
        if matched:
            current = matched
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items() if any(x.strip() for x in v)}

def _parse_experience(block: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    chunks = re.split(r"\n{2,}", block)
    for chunk in chunks:
        lines = [l for l in chunk.splitlines() if l.strip()]
        if not lines:
            continue
        title = lines[0]
        company = lines[1] if len(lines) > 1 else ""
        dates = DATE_RE.findall(chunk)
        items.append({
            "title": title,
            "company": company,
            "start": dates[0] if dates else None,
            "end": dates[1] if len(dates) > 1 else None,
            "description": " ".join(lines[2:]) if len(lines) > 2 else "",
        })
    return items[:12]

def _parse_education(block: str) -> List[Dict[str, Any]]:
    items = []
    for chunk in re.split(r"\n{2,}", block):
        lines = [l for l in chunk.splitlines() if l.strip()]
        if not lines:
            continue
        years = DATE_RE.findall(chunk)
        items.append({
            "school": lines[0],
            "degree": lines[1] if len(lines) > 1 else "",
            "year": years[-1] if years else None,
        })
    return items[:8]

def _extract_skills(text: str, skills_section: str) -> List[str]:
    found = set()
    hay = f"{skills_section}\n{text}".lower()
    for tech in TECH_VOCAB:
        if re.search(rf"\b{re.escape(tech)}\b", hay):
            found.add(tech)
    if skills_section:
        for token in re.split(r"[,|/•\n]", skills_section):
            t = token.strip()
            if 1 < len(t) < 40:
                found.add(t)
    return sorted(found)

def parse_resume_bytes(data: bytes, content_type: str, filename: str) -> Dict[str, Any]:
    lower = filename.lower()
    if "pdf" in content_type or lower.endswith(".pdf"):
        text = extract_text_from_pdf(data)
    elif "word" in content_type or lower.endswith(".docx"):
        text = extract_text_from_docx(data)
    else:
        raise ValueError("Unsupported resume format. Upload PDF or DOCX.")
    sections = _split_sections(text)
    email_match = EMAIL_RE.search(text)
    phone_match = PHONE_RE.search(text)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    name = lines[0] if lines else None
    experience = _parse_experience(sections.get("experience", ""))
    education = _parse_education(sections.get("education", ""))
    skills = _extract_skills(text, sections.get("skills", ""))
    companies = sorted({e.get("company") for e in experience if e.get("company")})
    technologies = [s for s in skills if s.lower() in TECH_VOCAB]
    projects = []
    if sections.get("projects"):
        for chunk in re.split(r"\n{2,}", sections["projects"]):
            if chunk.strip():
                projects.append({"name": chunk.splitlines()[0], "description": chunk})
    return {
        "name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "summary": sections.get("summary", "")[:1500] or None,
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "technologies": technologies,
        "companies": companies,
        "dates": DATE_RE.findall(text)[:40],
        "raw_sections": {k: v[:2000] for k, v in sections.items()},
    }, text
