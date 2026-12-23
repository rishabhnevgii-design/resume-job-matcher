import re
from docx import Document
from pypdf import PdfReader

ACTION_VERBS = {
    "achieved", "analyzed", "automated", "built", "collaborated", "created",
    "debugged", "delivered", "deployed", "designed", "developed", "engineered",
    "enhanced", "implemented", "improved", "integrated", "launched", "led",
    "managed", "migrated", "optimized", "organized", "reduced", "resolved",
    "streamlined", "tested", "trained",
}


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
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        parts.append(cell.text.strip())
        return "\n".join(parts)

    return ""


def audit_resume_ats(resume_text: str) -> dict:
    """Audit Searchability and Impact/Formatting signals (Jobscan-style)."""
    lower = resume_text.lower()
    words = re.findall(r"[a-zA-Z]+", lower)
    word_count = len(resume_text.split())

    has_email = bool(re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", resume_text))
    has_phone = bool(re.search(r"(\+?\d[\d\s\-()]{7,}\d)", resume_text))
    has_links = any(site in lower for site in ["github.com", "linkedin.com", "portfolio", "http"])
    found_sections = [sec for sec in ["education", "skills", "projects", "experience"] if sec in lower]

    metrics_found = re.findall(
        r"\b\d+%|\b\d+\+|\b\d+\s*(?:users|projects|apis|hours|days|ms|x|rows|clients)\b",
        lower,
    )
    verbs_found = sorted({w for w in words if w in ACTION_VERBS})

    searchability = [
        {
            "check": "Contact Email",
            "passed": has_email,
            "detail": "Email detected." if has_email else "Add a clear email address at the top.",
        },
        {
            "check": "Phone Number",
            "passed": has_phone,
            "detail": "Phone number detected." if has_phone else "Include a reachable phone number.",
        },
        {
            "check": "GitHub / LinkedIn URL",
            "passed": has_links,
            "detail": "Profile link detected." if has_links else "Add your GitHub or LinkedIn link.",
        },
        {
            "check": "Standard Section Headings",
            "passed": len(found_sections) >= 3,
            "detail": f"Found {len(found_sections)}/4 sections ({', '.join(s.title() for s in found_sections) or 'None'}).",
        },
        {
            "check": "Readable Word Count (>= 100 words)",
            "passed": word_count >= 100,
            "detail": f"Extracted {word_count} words cleanly.",
        },
    ]

    impact_formatting = [
        {
            "check": "Measurable Results / Metrics",
            "passed": len(metrics_found) >= 2,
            "detail": (
                f"Found {len(metrics_found)} quantified metrics."
                if len(metrics_found) >= 2
                else "Add numbers or % to bullet points (e.g., 'Reduced runtime by 30%')."
            ),
        },
        {
            "check": "Strong Action Verbs",
            "passed": len(verbs_found) >= 3,
            "detail": (
                f"Detected {len(verbs_found)} action verbs ({', '.join(verbs_found[:5])})."
                if verbs_found
                else "Start bullets with strong verbs like Built, Designed, Optimized."
            ),
        },
        {
            "check": "Ideal Resume Length (250–850 words)",
            "passed": 250 <= word_count <= 850,
            "detail": f"Current length: {word_count} words.",
        },
    ]

    return {
        "searchability": searchability,
        "impact_formatting": impact_formatting,
        "word_count": word_count,
    }
