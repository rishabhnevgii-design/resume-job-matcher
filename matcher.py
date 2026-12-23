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

TECH_SKILLS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "git", "github",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "streamlit",
    "flask", "django", "fastapi", "react", "node", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "matplotlib", "plotly", "power bi",
    "tableau", "excel", "rest api", "apis", "json", "oop", "data structures",
    "algorithms", "machine learning", "deep learning", "nlp", "agile",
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


def extract_tech_skills(text: str) -> set[str]:
    """Detect known technical skills (including multi-word skills)."""
    lower = text.lower()
    found = set()
    for skill in TECH_SKILLS:
        pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
        if re.search(pattern, lower):
            found.add(skill)
    return found


def compute_tfidf_similarity(resume_text: str, job_text: str) -> int:
    """Compute text similarity (0-100) using TF-IDF + Cosine Similarity."""
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([resume_text, job_text])
        similarity = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(similarity) * 100)
    except ValueError:
        return 0


def generate_suggestions(
    resume_text: str,
    missing: list[str],
    tech_missing: list[str],
    tfidf_score: int,
) -> list[str]:
    """Generate actionable resume improvement suggestions based on the analysis."""
    suggestions = []
    word_count = len(resume_text.split())

    if tech_missing:
        top_tech = ", ".join(tech_missing[:5])
        suggestions.append(
            f"**Bridge technical skill gaps:** The job lists `{top_tech}`. If you have used any of these, highlight them clearly in your **Skills** and **Projects** sections."
        )

    if missing:
        top_terms = ", ".join(missing[:5])
        suggestions.append(
            f"**Incorporate role keywords:** Consider naturally weaving high-priority job terms (`{top_terms}`) into your project bullet points."
        )

    # Check for measurable achievements (numbers, percentages, counts)
    metrics_found = re.findall(r"\b\d+%|\b\d+\+|\b\d+\s*(?:users|projects|apis|hours|days|ms|x)\b", resume_text.lower())
    if len(metrics_found) < 2:
        suggestions.append(
            "**Quantify your impact:** Add numbers to your bullet points (e.g., *'Reduced load time by 30%'*, *'Built 3 REST APIs'*, or *'Analyzed 5,000+ rows'*)."
        )

    if word_count < 250:
        suggestions.append(
            f"**Expand project details:** Your resume is fairly short ({word_count} words). Add 2–3 descriptive bullet points per project explaining what you built and the tools used."
        )
    elif word_count > 850:
        suggestions.append(
            f"**Trim for readability:** Your resume is {word_count} words. For student/internship roles, aiming for a focused 1-page resume (350–700 words) works best."
        )

    if tfidf_score < 30:
        suggestions.append(
            "**Align phrasing with the job post:** Your TF-IDF similarity is low—try describing your experience using terminology closer to the job description."
        )

    if not suggestions:
        suggestions.append(
            "**Strong alignment!** Your resume already covers the key terms and structure well. Proofread carefully for formatting and clarity before applying."
        )

    return suggestions


def analyze_match(resume_text: str, job_text: str) -> dict:
    """Run keyword coverage, tech-skill gap, TF-IDF similarity, and suggestions."""
    resume_counts = Counter(clean_words(resume_text))
    job_counts = Counter(clean_words(job_text))

    if not job_counts:
        return {
            "overall_score": 0,
            "keyword_score": 0,
            "tfidf_score": 0,
            "matched": [],
            "missing": [],
            "tech_matched": [],
            "tech_missing": [],
            "top_comparison": [],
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
    # Custom weighted score: 65% direct keyword coverage + 35% TF-IDF cosine similarity
    overall_score = min(100, round(0.65 * keyword_score + 0.35 * tfidf_score))

    resume_tech = extract_tech_skills(resume_text)
    job_tech = extract_tech_skills(job_text)
    tech_matched = sorted(resume_tech & job_tech)
    tech_missing = sorted(job_tech - resume_tech)

    top_terms = [word for word, _ in job_counts.most_common(10)]
    top_comparison = [
        {
            "keyword": word,
            "job_count": job_counts[word],
            "resume_count": resume_counts.get(word, 0),
        }
        for word in top_terms
    ]

    suggestions = generate_suggestions(resume_text, missing, tech_missing, tfidf_score)

    return {
        "overall_score": overall_score,
        "keyword_score": keyword_score,
        "tfidf_score": tfidf_score,
        "matched": matched,
        "missing": missing[:20],
        "tech_matched": tech_matched,
        "tech_missing": tech_missing,
        "top_comparison": top_comparison,
        "suggestions": suggestions,
    }