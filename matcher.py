import html
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "will", "would", "can", "could", "should", "into",
    "about", "your", "you", "our", "they", "their", "them", "been", "being",
    "not", "but", "all", "any", "more", "than", "other", "such", "also",
    "work", "working", "experience", "role", "team", "skills", "ability",
    "looking", "required", "preferred", "including", "using", "strong",
    "knowledge", "good", "plus", "years", "year", "candidate", "responsibilities",
}

HARD_SKILLS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "git", "github",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "streamlit",
    "flask", "django", "fastapi", "react", "node", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "matplotlib", "plotly", "power bi",
    "tableau", "excel", "rest api", "apis", "json", "oop", "data structures",
    "algorithms", "machine learning", "deep learning", "nlp", "unit testing",
    "ci/cd", "version control", "web scraping", "data visualization",
}

SOFT_SKILLS = {
    "communication", "teamwork", "collaboration", "leadership", "problem solving",
    "problem-solving", "time management", "adaptability", "critical thinking",
    "analytical", "attention to detail", "agile", "mentoring", "presentation",
    "ownership", "creativity", "self-motivated", "interpersonal",
}


def clean_words(text: str) -> list[str]:
    """Extract meaningful lowercase tokens."""
    words = re.findall(r"[a-z0-9+#.-]+", text.lower())
    cleaned = []
    for w in words:
        w = w.strip(".-")
        if len(w) >= 2 and w not in STOP_WORDS and not w.isdigit():
            cleaned.append(w)
    return cleaned


def count_skill_occurrences(text: str, skill: str) -> int:
    """Count occurrences of a single-word or multi-word skill."""
    pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
    return len(re.findall(pattern, text.lower()))


def build_skill_matrix(resume_text: str, job_text: str, skill_bank: set[str]) -> tuple[list[dict], list[str], list[str]]:
    """Build a Jobscan-style comparison matrix for skills mentioned in the job post."""
    rows = []
    matched = []
    missing = []

    for skill in sorted(skill_bank):
        job_count = count_skill_occurrences(job_text, skill)
        if job_count > 0:
            res_count = count_skill_occurrences(resume_text, skill)
            status = "✅ Matched" if res_count > 0 else "❌ Missing"
            rows.append(
                {
                    "Skill": skill.upper() if skill in {"sql", "aws", "gcp", "oop", "nlp", "css", "html", "apis", "ci/cd"} else skill.title(),
                    "Your Resume": res_count,
                    "Job Post": job_count,
                    "Status": status,
                }
            )
            if res_count > 0:
                matched.append(skill)
            else:
                missing.append(skill)

    # Sort missing skills first, then by highest demand in the job post
    rows.sort(key=lambda r: (r["Your Resume"] > 0, -r["Job Post"], r["Skill"]))
    return rows, matched, missing


def compute_tfidf_similarity(resume_text: str, job_text: str) -> int:
    """Compute text similarity (0-100) using TF-IDF + Cosine Similarity."""
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([resume_text, job_text])
        similarity = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(similarity) * 100)
    except ValueError:
        return 0


def highlight_job_text(job_text: str, matched: set[str], missing: set[str]) -> str:
    """Return HTML with matched words in green and missing keywords in red."""
    parts = re.split(r"([a-zA-Z0-9+#.-]+)", job_text)
    rendered = []

    for part in parts:
        token = part.lower().strip(".-")
        escaped = html.escape(part)
        if token and token in matched:
            rendered.append(
                f'<span style="background:#DCFCE7;color:#166534;padding:1px 5px;border-radius:4px;font-weight:600;">{escaped}</span>'
            )
        elif token and token in missing:
            rendered.append(
                f'<span style="background:#FEE2E2;color:#991B1B;padding:1px 5px;border-radius:4px;font-weight:600;">{escaped}</span>'
            )
        else:
            rendered.append(escaped.replace("\n", "<br>"))

    return "".join(rendered)


def generate_suggestions(
    resume_text: str,
    missing: list[str],
    hard_missing: list[str],
    soft_missing: list[str],
    tfidf_score: int,
) -> list[str]:
    """Generate actionable resume improvement suggestions."""
    suggestions = []
    word_count = len(resume_text.split())

    if hard_missing:
        top_hard = ", ".join(hard_missing[:5])
        suggestions.append(
            f"**Close hard-skill gaps:** The job post emphasizes `{top_hard}`. If you have experience with any of these, add them explicitly to your **Skills** and **Projects**."
        )

    if soft_missing:
        top_soft = ", ".join(soft_missing[:4])
        suggestions.append(
            f"**Reflect soft skills:** Consider demonstrating `{top_soft}` through your project or teamwork bullet points."
        )

    if missing:
        top_terms = ", ".join(missing[:5])
        suggestions.append(
            f"**Weave in top role keywords:** High-frequency job terms missing from your resume include `{top_terms}`."
        )

    metrics_found = re.findall(
        r"\b\d+%|\b\d+\+|\b\d+\s*(?:users|projects|apis|hours|days|ms|x|rows|clients)\b",
        resume_text.lower(),
    )
    if len(metrics_found) < 2:
        suggestions.append(
            "**Quantify your achievements:** Add measurable numbers (e.g., *'Improved speed by 30%'*, *'Built 3 REST APIs'*, or *'Tested 50+ cases'*)."
        )

    if word_count < 250:
        suggestions.append(
            f"**Add more project depth:** At {word_count} words, your resume is brief. Aim for 2–3 impact-driven bullets per project."
        )
    elif word_count > 850:
        suggestions.append(
            f"**Tighten for 1-page clarity:** At {word_count} words, trimming older or repetitive details will improve readability."
        )

    if tfidf_score < 30:
        suggestions.append(
            "**Mirror job terminology:** Your TF-IDF similarity is low—try phrasing your experience using wording closer to the job description."
        )

    if not suggestions:
        suggestions.append(
            "**Strong alignment!** Your resume already covers the key hard/soft skills and structure well."
        )

    return suggestions


def analyze_match(resume_text: str, job_text: str) -> dict:
    """Run full Jobscan-inspired keyword, hard/soft skill, and TF-IDF analysis."""
    resume_counts = Counter(clean_words(resume_text))
    job_counts = Counter(clean_words(job_text))

    if not job_counts:
        return {
            "overall_score": 0,
            "keyword_score": 0,
            "tfidf_score": 0,
            "matched": [],
            "missing": [],
            "hard_matrix": [],
            "soft_matrix": [],
            "hard_matched": [],
            "hard_missing": [],
            "soft_matched": [],
            "soft_missing": [],
            "top_comparison": [],
            "highlighted_job_html": html.escape(job_text),
            "suggestions": [],
        }

    resume_words = set(resume_counts.keys())
    job_words = set(job_counts.keys())

    matched = sorted(resume_words & job_words)
    missing = sorted(
        job_words - resume_words,
        key=lambda w: job_counts[w],
        reverse=True,
    )

    keyword_score = round((len(matched) / len(job_words)) * 100)
    tfidf_score = compute_tfidf_similarity(resume_text, job_text)
    overall_score = min(100, round(0.65 * keyword_score + 0.35 * tfidf_score))

    hard_matrix, hard_matched, hard_missing = build_skill_matrix(resume_text, job_text, HARD_SKILLS)
    soft_matrix, soft_matched, soft_missing = build_skill_matrix(resume_text, job_text, SOFT_SKILLS)

    top_terms = [word for word, _ in job_counts.most_common(10)]
    top_comparison = [
        {
            "keyword": word,
            "job_count": job_counts[word],
            "resume_count": resume_counts.get(word, 0),
        }
        for word in top_terms
    ]

    highlighted_job_html = highlight_job_text(job_text, set(matched), set(missing[:25]))
    suggestions = generate_suggestions(resume_text, missing, hard_missing, soft_missing, tfidf_score)

    return {
        "overall_score": overall_score,
        "keyword_score": keyword_score,
        "tfidf_score": tfidf_score,
        "matched": matched,
        "missing": missing[:20],
        "hard_matrix": hard_matrix,
        "soft_matrix": soft_matrix,
        "hard_matched": hard_matched,
        "hard_missing": hard_missing,
        "soft_matched": soft_matched,
        "soft_missing": soft_missing,
        "top_comparison": top_comparison,
        "highlighted_job_html": highlighted_job_html,
        "suggestions": suggestions,
    }
