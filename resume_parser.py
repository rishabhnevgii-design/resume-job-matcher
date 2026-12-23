import re
from docx import Document
from pypdf import PdfReader


def extract_text(uploaded_file) -> str:
    """Extract plain text from PDF, DOCX, or TXT files."""
    filename = uploaded_file.name.lower()

    if filename.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    if filename.endswith(".docx"):
        doc = Document(uploaded_file)
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        # Many resumes use tables for layout, so extract table text too
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        parts.append(cell.text.strip())
        return "\n".join(parts)

    return ""


def audit_resume_ats(resume_text: str) -> list[dict]:
    """Check basic ATS-readiness signals in the extracted resume text."""
    lower = resume_text.lower()
    word_count = len(resume_text.split())

    has_email = bool(re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", resume_text))
    has_phone = bool(re.search(r"(\+?\d[\d\s\-()]{7,}\d)", resume_text))
    has_links = any(site in lower for site in ["github.com", "linkedin.com", "portfolio", "http"])
    has_sections = sum(
        1 for sec in ["education", "skills", "projects", "experience"] if sec in lower
    )

    return [
        {
            "check": "Contact Email Found",
            "passed": has_email,
            "detail": "Email detected" if has_email else "Add a clear email address at the top.",
        },
        {
            "check": "Phone Number Found",
            "passed": has_phone,
            "detail": "Phone number detected" if has_phone else "Include a reachable phone number.",
        },
        {
            "check": "GitHub / LinkedIn Link",
            "passed": has_links,
            "detail": "Profile link detected" if has_links else "Add your GitHub or LinkedIn URL.",
        },
        {
            "check": "Core Resume Sections",
            "passed": has_sections >= 3,
            "detail": f"Detected {has_sections}/4 standard sections (Education, Skills, Projects, Experience).",
        },
        {
            "check": "Ideal Word Count (250–850 words)",
            "passed": 250 <= word_count <= 850,
            "detail": f"Your resume has {word_count} words.",
        },
    ]