import html
import plotly.graph_objects as go
import streamlit as st
from matcher import analyze_match
from resume_parser import audit_resume_ats, extract_text

st.set_page_config(
    page_title="Resume Keyword & Job Match Analyzer",
    page_icon="📄",
    layout="wide",
)

# --- Custom Styling ---
st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        padding: 24px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 18px;
    }
    .hero-box h1 {
        margin: 0;
        font-size: 1.9rem;
        color: white;
    }
    .hero-box p {
        margin: 6px 0 0 0;
        opacity: 0.92;
        font-size: 1rem;
    }
    .pill-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 8px;
    }
    .pill-match {
        background-color: #ECFDF5;
        color: #065F46;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        border: 1px solid #A7F3D0;
    }
    .pill-miss {
        background-color: #FEF2F2;
        color: #991B1B;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        border: 1px solid #FECACA;
    }
    .pill-tech {
        background-color: #EEF2FF;
        color: #3730A3;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        border: 1px solid #C7D2FE;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_pills(words: list[str], css_class: str) -> str:
    badges = [f'<span class="{css_class}">{html.escape(w)}</span>' for w in words]
    return f'<div class="pill-container">{"".join(badges)}</div>'


def make_gauge_chart(score: int) -> go.Figure:
    bar_color = "#10B981" if score >= 75 else ("#F59E0B" if score >= 50 else "#EF4444")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 38}},
            title={"text": "Weighted Match Score", "font": {"size": 15}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": bar_color},
                "steps": [
                    {"range": [0, 50], "color": "#FEE2E2"},
                    {"range": [50, 75], "color": "#FEF3C7"},
                    {"range": [75, 100], "color": "#D1FAE5"},
                ],
            },
        )
    )
    fig.update_layout(height=270, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def make_coverage_donut(matched_count: int, missing_count: int) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Matched Keywords", "Missing Keywords"],
                values=[matched_count, missing_count],
                hole=0.58,
                marker_colors=["#10B981", "#EF4444"],
                textinfo="label+percent",
            )
        ]
    )
    fig.update_layout(
        title="Keyword Coverage Breakdown",
        height=270,
        margin=dict(l=15, r=15, t=45, b=10),
        showlegend=False,
    )
    return fig


def make_comparison_chart(top_comparison: list[dict]) -> go.Figure:
    keywords = [item["keyword"] for item in top_comparison][::-1]
    job_counts = [item["job_count"] for item in top_comparison][::-1]
    res_counts = [item["resume_count"] for item in top_comparison][::-1]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Job Description", y=keywords, x=job_counts, orientation="h", marker_color="#4F46E5"))
    fig.add_trace(go.Bar(name="Your Resume", y=keywords, x=res_counts, orientation="h", marker_color="#10B981"))
    fig.update_layout(
        title="Top 10 Job Keywords: Job vs. Resume Frequency",
        barmode="group",
        height=300,
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


# --- Sample Demo Content ---
SAMPLE_RESUME = """Aarav Sharma
aarav.sharma@example.com | +91-9876543210 | github.com/aaravsharma | linkedin.com/in/aaravsharma

EDUCATION
B.Tech in Computer Science (2nd Year) — ABC Institute of Technology

SKILLS
Languages & Tools: Python, SQL, Git, GitHub, HTML, CSS, Streamlit, Pandas
Core Concepts: Data Structures, Algorithms, OOP

PROJECTS
Resume Keyword & Job Match Analyzer
- Built an interactive Python and Streamlit web app that parses PDF and DOCX resumes.
- Implemented keyword matching and TF-IDF similarity scoring across 50+ test job posts.
- Visualized keyword coverage and skill gaps using Plotly charts.

Student Expense Tracker CLI
- Created a Python + SQLite expense tracker supporting category budgets and CSV export.
"""

SAMPLE_JD = """We are seeking a Python Developer Intern with strong skills in Python, SQL, Git, GitHub, and REST APIs.
Experience with Streamlit, Pandas, Plotly, Scikit-learn, Docker, Data Structures, and Algorithms is preferred.
You will build clean backend APIs, work with JSON data, collaborate using Agile workflows, and write unit tests."""

# --- Sidebar ---
with st.sidebar:
    st.header("📄 Match Analyzer")
    st.caption("Built with Python, Scikit-learn & Plotly")
    st.divider()
    use_demo = st.checkbox("✨ Load Sample Resume & Job (Demo)")
    st.divider()
    st.markdown(
        """
        **Scoring Formula:**
        - **65%** Direct Keyword Coverage
        - **35%** TF-IDF Cosine Similarity
        """
    )
    st.info(
        "**Note:** This weighted score is a custom text-matching heuristic to help you tailor your resume—not an official ATS hiring prediction."
    )

# --- Hero Header ---
st.markdown(
    """
    <div class="hero-box">
        <h1>📄 Resume Keyword & Job Match Analyzer</h1>
        <p>Compare your resume (PDF, DOCX, or TXT) against any job post to uncover keyword gaps, technical skill coverage, and improvement ideas.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Input Columns ---
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.subheader("1️⃣ Resume Input")
    if use_demo:
        st.success("Demo Mode: Loaded sample 2nd-year CS student resume.")
        with st.expander("Preview Sample Resume"):
            st.text(SAMPLE_RESUME)
        uploaded_file = None
    else:
        uploaded_file = st.file_uploader(
            "Upload your resume (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt"],
        )

with col_right:
    st.subheader("2️⃣ Target Job Description")
    job_description = st.text_area(
        "Paste the job post below",
        value=SAMPLE_JD if use_demo else "",
        height=175,
        placeholder="Paste the full job requirements from LinkedIn, Internshala, etc...",
    )

analyze_btn = st.button("🚀 Analyze Resume Match", type="primary", use_container_width=True)

# --- Analysis Output ---
if analyze_btn:
    if not use_demo and not uploaded_file:
        st.warning("Please upload your resume or turn on Demo Mode in the sidebar.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("Analyzing keywords, skills, and text similarity..."):
            if use_demo:
                resume_text = SAMPLE_RESUME
                source_name = "sample_student_resume.txt"
            else:
                resume_text = extract_text(uploaded_file)
                source_name = uploaded_file.name

        if not resume_text.strip():
            st.error("Could not extract text from this file. Make sure it isn't a scanned image PDF.")
        else:
            res = analyze_match(resume_text, job_description)
            structure_checks = audit_resume_ats(resume_text)
            overall = res["overall_score"]

            verdict = "Strong Alignment 🔥" if overall >= 75 else ("Good Base 👍" if overall >= 50 else "Needs Tailoring 🛠️")

            st.divider()

            # Top KPI Row
            total_tech = len(res["tech_matched"]) + len(res["tech_missing"])
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Weighted Match Score", f"{overall}%", verdict)
            k2.metric("Keyword Coverage", f"{res['keyword_score']}%")
            k3.metric("TF-IDF Similarity", f"{res['tfidf_score']}%")
            k4.metric("Tech Skills Matched", f"{len(res['tech_matched'])}/{total_tech}")

            st.caption(
                "ℹ️ *Score = 65% Keyword Coverage + 35% TF-IDF Cosine Similarity. Use this as tailoring guidance, not an actual ATS hiring prediction.*"
            )

            # Visual Charts Row (Gauge + Keyword Coverage Donut)
            ch1, ch2 = st.columns(2, gap="large")
            with ch1:
                st.plotly_chart(make_gauge_chart(overall), use_container_width=True)
            with ch2:
                st.plotly_chart(
                    make_coverage_donut(len(res["matched"]), len(res["missing"])),
                    use_container_width=True,
                )

            if res["top_comparison"]:
                st.plotly_chart(make_comparison_chart(res["top_comparison"]), use_container_width=True)

            # Detailed Tabs
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "💡 Improvement Suggestions",
                "💻 Tech Skills Gap",
                "🏷️ All Keywords",
                "📋 Structure Check",
                "📥 Export & Text",
            ])

            with tab1:
                st.markdown("#### Personalized Resume Suggestions")
                for tip in res["suggestions"]:
                    st.info(tip)

            with tab2:
                tc1, tc2 = st.columns(2, gap="large")
                with tc1:
                    st.markdown("#### ✅ Matched Tech Skills")
                    if res["tech_matched"]:
                        st.markdown(render_pills(res["tech_matched"], "pill-tech"), unsafe_allow_html=True)
                    else:
                        st.info("No matching tech skills detected from the job description.")
                with tc2:
                    st.markdown("#### ❌ Missing Tech Skills")
                    if res["tech_missing"]:
                        st.markdown(render_pills(res["tech_missing"], "pill-miss"), unsafe_allow_html=True)
                    else:
                        st.success("Great! Every detected tech skill is on your resume.")

            with tab3:
                kc1, kc2 = st.columns(2, gap="large")
                with kc1:
                    st.markdown(f"#### ✅ Matched Keywords ({len(res['matched'])})")
                    if res["matched"]:
                        st.markdown(render_pills(res["matched"], "pill-match"), unsafe_allow_html=True)
                    else:
                        st.info("No keyword matches found.")
                with kc2:
                    st.markdown(f"#### ❌ Top Missing Keywords ({len(res['missing'])})")
                    if res["missing"]:
                        st.markdown(render_pills(res["missing"], "pill-miss"), unsafe_allow_html=True)
                    else:
                        st.success("All keywords covered!")

            with tab4:
                st.markdown("#### Basic Resume Structure Checklist")
                passed_count = sum(1 for item in structure_checks if item["passed"])
                st.progress(passed_count / len(structure_checks))
                for item in structure_checks:
                    icon = "✅" if item["passed"] else "⚠️"
                    st.markdown(f"**{icon} {item['check']}** — {item['detail']}")

            with tab5:
                clean_tips = "\n".join(f"- {tip.replace('**', '').replace('`', '')}" for tip in res["suggestions"])
                report = (
                    f"RESUME KEYWORD & JOB MATCH REPORT\n"
                    f"=================================\n"
                    f"File: {source_name}\n"
                    f"Weighted Match Score: {overall}% ({verdict})\n"
                    f"  Formula: 65% Keyword Coverage ({res['keyword_score']}%) + 35% TF-IDF Similarity ({res['tfidf_score']}%)\n"
                    f"  Note: Custom text-matching metric for resume tailoring (not an official ATS prediction).\n\n"
                    f"Missing Tech Skills: {', '.join(res['tech_missing']) or 'None'}\n"
                    f"Matched Tech Skills: {', '.join(res['tech_matched']) or 'None'}\n\n"
                    f"Top Missing Keywords: {', '.join(res['missing']) or 'None'}\n"
                    f"Matched Keywords: {', '.join(res['matched']) or 'None'}\n\n"
                    f"Improvement Suggestions:\n{clean_tips}\n"
                )
                st.download_button(
                    "⬇️ Download Full Analysis Report (.txt)",
                    data=report,
                    file_name="resume_match_report.txt",
                    mime="text/plain",
                )
                with st.expander("View Extracted Resume Text"):
                    st.text(resume_text)