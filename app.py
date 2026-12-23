import html
import plotly.graph_objects as go
import streamlit as st
from matcher import analyze_match
from resume_parser import audit_resume_ats, extract_text

st.set_page_config(
    page_title="Resume Match & Skill Gap Analyzer",
    page_icon="🎯",
    layout="wide",
)

# --- Custom Jobscan-Inspired Styling ---
st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #312E81 0%, #4F46E5 55%, #7C3AED 100%);
        padding: 22px 26px;
        border-radius: 16px;
        color: white;
        margin-bottom: 18px;
    }
    .hero-box h1 {
        margin: 0;
        font-size: 1.85rem;
        color: white;
    }
    .hero-box p {
        margin: 6px 0 0 0;
        opacity: 0.92;
        font-size: 0.98rem;
    }
    .scorecard-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }
    .highlight-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px;
        line-height: 1.8;
        font-size: 0.96rem;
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
    </style>
    """,
    unsafe_allow_html=True,
)


def render_pills(words: list[str], css_class: str) -> str:
    badges = [f'<span class="{css_class}">{html.escape(w)}</span>' for w in words]
    return f'<div class="pill-container">{"".join(badges)}</div>'


def make_ring_chart(score: int) -> go.Figure:
    ring_color = "#10B981" if score >= 75 else ("#F59E0B" if score >= 50 else "#EF4444")
    fig = go.Figure(
        data=[
            go.Pie(
                values=[score, max(0, 100 - score)],
                hole=0.74,
                marker_colors=[ring_color, "#E2E8F0"],
                textinfo="none",
                sort=False,
                hoverinfo="skip",
            )
        ]
    )
    fig.add_annotation(
        text=f"<b>{score}%</b><br><span style='font-size:13px;color:#64748B'>Match Rate</span>",
        x=0.5,
        y=0.5,
        font_size=30,
        showarrow=False,
    )
    fig.update_layout(
        height=230,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
    )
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
        height=260,
        margin=dict(l=15, r=15, t=45, b=10),
        showlegend=False,
    )
    return fig


def make_comparison_chart(top_comparison: list[dict]) -> go.Figure:
    keywords = [item["keyword"] for item in top_comparison][::-1]
    job_counts = [item["job_count"] for item in top_comparison][::-1]
    res_counts = [item["resume_count"] for item in top_comparison][::-1]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Job Post", y=keywords, x=job_counts, orientation="h", marker_color="#4F46E5"))
    fig.add_trace(go.Bar(name="Your Resume", y=keywords, x=res_counts, orientation="h", marker_color="#10B981"))
    fig.update_layout(
        title="Top 10 Job Keywords: Job Post vs. Your Resume",
        barmode="group",
        height=290,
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
- Developed a Python + SQLite expense tracker supporting category budgets and CSV export.
"""

SAMPLE_JD = """We are seeking a Python Developer Intern with strong skills in Python, SQL, Git, GitHub, and REST APIs.
Experience with Streamlit, Pandas, Plotly, Scikit-learn, Docker, Data Structures, and Algorithms is preferred.
You will build clean backend APIs, work with JSON data, collaborate using Agile workflows, write unit tests, and bring strong problem solving, teamwork, and communication skills."""

# --- Sidebar ---
with st.sidebar:
    st.header("🎯 Resume Match Analyzer")
    st.caption("Jobscan-inspired keyword & skill gap analyzer")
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
        "**Disclaimer:** This score is a custom text-comparison heuristic for resume tailoring—not an official ATS hiring prediction."
    )

# --- Hero Header ---
st.markdown(
    """
    <div class="hero-box">
        <h1>🎯 Resume Match & Skill Gap Analyzer</h1>
        <p>Compare your resume against any job description with a Jobscan-style scorecard, Hard & Soft skills matrix, highlighted gaps, and live re-scanning.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Input Section ---
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.subheader("1️⃣ Resume")
    if use_demo:
        st.success("Demo Mode: Using sample 2nd-year CS student resume.")
        uploaded_file = None
    else:
        uploaded_file = st.file_uploader(
            "Upload your resume (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt"],
        )

with col_right:
    st.subheader("2️⃣ Job Description")
    job_description = st.text_area(
        "Paste the target job post below",
        value=SAMPLE_JD if use_demo else "",
        height=150,
        placeholder="Paste the full job requirements from LinkedIn, Internshala, etc...",
    )

analyze_btn = st.button("🚀 Scan Resume vs. Job Post", type="primary", use_container_width=True)

if analyze_btn:
    if not use_demo and not uploaded_file:
        st.warning("Please upload your resume or turn on Demo Mode in the sidebar.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("Scanning resume, hard/soft skills, and keyword alignment..."):
            if use_demo:
                resume_text = SAMPLE_RESUME
                source_name = "sample_student_resume.txt"
            else:
                resume_text = extract_text(uploaded_file)
                source_name = uploaded_file.name

        if not resume_text.strip():
            st.error("Could not extract text from this file. Make sure it isn't a scanned image PDF.")
        else:
            st.session_state["active_resume_text"] = resume_text
            st.session_state["active_job_text"] = job_description
            st.session_state["active_source_name"] = source_name
            st.session_state["editor_resume_text"] = resume_text
            st.session_state["previous_score"] = None
            st.session_state["analysis_ready"] = True

# --- Jobscan-Style Split Results Dashboard ---
if st.session_state.get("analysis_ready"):
    active_resume = st.session_state["active_resume_text"]
    active_job = st.session_state["active_job_text"]
    source_name = st.session_state["active_source_name"]

    res = analyze_match(active_resume, active_job)
    audit = audit_resume_ats(active_resume)
    overall = res["overall_score"]
    prev_score = st.session_state.get("previous_score")

    search_checks = audit["searchability"]
    impact_checks = audit["impact_formatting"]
    search_pass = sum(1 for c in search_checks if c["passed"])
    impact_pass = sum(1 for c in impact_checks if c["passed"])

    hard_total = len(res["hard_matched"]) + len(res["hard_missing"])
    soft_total = len(res["soft_matched"]) + len(res["soft_missing"])

    st.divider()

    # Left = Scorecard Panel | Right = Detailed Analysis Tabs
    left_panel, right_panel = st.columns([1, 2.2], gap="large")

    with left_panel:
        st.markdown("### 📋 Match Scorecard")
        st.plotly_chart(make_ring_chart(overall), use_container_width=True)

        if prev_score is not None:
            diff = overall - prev_score
            if diff > 0:
                st.success(f"Score improved by **+{diff}%** after your edits! 🎉")
            elif diff < 0:
                st.warning(f"Score changed by **{diff}%** after your edits.")
            else:
                st.info("Score stayed the same after your edits.")

        k1, k2 = st.columns(2)
        k1.metric("Keyword Match", f"{res['keyword_score']}%")
        k2.metric("TF-IDF Score", f"{res['tfidf_score']}%")

        st.caption(
            "65% Keyword Coverage + 35% TF-IDF Cosine Similarity (tailoring aid, not an official ATS prediction)."
        )

        st.markdown("#### Category Breakdown")
        st.markdown(f"**🔍 Searchability:** `{search_pass}/{len(search_checks)} passed`")
        st.progress(search_pass / len(search_checks))

        hard_ratio = (len(res["hard_matched"]) / hard_total) if hard_total else 1.0
        st.markdown(f"**💻 Hard Skills:** `{len(res['hard_matched'])}/{hard_total} matched`")
        st.progress(hard_ratio)

        soft_ratio = (len(res["soft_matched"]) / soft_total) if soft_total else 1.0
        st.markdown(f"**🤝 Soft Skills:** `{len(res['soft_matched'])}/{soft_total} matched`")
        st.progress(soft_ratio)

        st.markdown(f"**📈 Impact & Formatting:** `{impact_pass}/{len(impact_checks)} passed`")
        st.progress(impact_pass / len(impact_checks))

    with right_panel:
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Skills Matrix",
            "🖍️ Highlighted Job Post",
            "✏️ Edit & Re-Scan",
            "💡 Suggestions & Audit",
            "📥 Export Report",
        ])

        with tab1:
            st.markdown("#### 💻 Hard Skills Comparison")
            if res["hard_matrix"]:
                st.dataframe(res["hard_matrix"], use_container_width=True, hide_index=True)
            else:
                st.info("No predefined hard skills detected in the job description.")

            st.markdown("#### 🤝 Soft Skills Comparison")
            if res["soft_matrix"]:
                st.dataframe(res["soft_matrix"], use_container_width=True, hide_index=True)
            else:
                st.info("No predefined soft skills detected in the job description.")

            c_left, c_right = st.columns(2, gap="medium")
            with c_left:
                st.plotly_chart(
                    make_coverage_donut(len(res["matched"]), len(res["missing"])),
                    use_container_width=True,
                )
            with c_right:
                if res["top_comparison"]:
                    st.plotly_chart(make_comparison_chart(res["top_comparison"]), use_container_width=True)

        with tab2:
            st.markdown("#### Job Description Keyword Highlights")
            st.caption("🟢 **Green** = Found in your resume  |  🔴 **Red** = Missing from your resume")
            st.markdown(
                f'<div class="highlight-box">{res["highlighted_job_html"]}</div>',
                unsafe_allow_html=True,
            )

            st.markdown("---")
            kc1, kc2 = st.columns(2, gap="large")
            with kc1:
                st.markdown(f"##### ✅ Matched Keywords ({len(res['matched'])})")
                if res["matched"]:
                    st.markdown(render_pills(res["matched"], "pill-match"), unsafe_allow_html=True)
                else:
                    st.info("No matched keywords.")
            with kc2:
                st.markdown(f"##### ❌ Top Missing Keywords ({len(res['missing'])})")
                if res["missing"]:
                    st.markdown(render_pills(res["missing"], "pill-miss"), unsafe_allow_html=True)
                else:
                    st.success("All keywords covered!")

        with tab3:
            st.markdown("#### ✏️ Live Resume Editor & Re-Scan")
            st.caption("Tweak your resume text below (e.g., add missing skills or metrics) and click **Re-Scan** to test the new score live!")
            edited_resume = st.text_area(
                "Resume Text",
                height=340,
                key="editor_resume_text",
            )
            if st.button("🔄 Re-Scan Edited Resume", type="primary"):
                st.session_state["previous_score"] = overall
                st.session_state["active_resume_text"] = edited_resume
                st.rerun()

        with tab4:
            st.markdown("#### 💡 Actionable Improvement Suggestions")
            for tip in res["suggestions"]:
                st.info(tip)

            col_s, col_i = st.columns(2, gap="large")
            with col_s:
                st.markdown("#### 🔍 Searchability Checks")
                for item in search_checks:
                    icon = "✅" if item["passed"] else "⚠️"
                    st.markdown(f"**{icon} {item['check']}** — {item['detail']}")
            with col_i:
                st.markdown("#### 📈 Impact & Formatting Checks")
                for item in impact_checks:
                    icon = "✅" if item["passed"] else "⚠️"
                    st.markdown(f"**{icon} {item['check']}** — {item['detail']}")

        with tab5:
            clean_tips = "\n".join(f"- {tip.replace('**', '').replace('`', '')}" for tip in res["suggestions"])
            report = (
                f"RESUME KEYWORD & SKILL GAP REPORT\n"
                f"=================================\n"
                f"File: {source_name}\n"
                f"Weighted Match Score: {overall}%\n"
                f"  Formula: 65% Keyword Coverage ({res['keyword_score']}%) + 35% TF-IDF Similarity ({res['tfidf_score']}%)\n"
                f"  Note: Custom text-matching heuristic for resume tailoring (not an official ATS hiring prediction).\n\n"
                f"Hard Skills Matched: {', '.join(res['hard_matched']) or 'None'}\n"
                f"Hard Skills Missing: {', '.join(res['hard_missing']) or 'None'}\n\n"
                f"Soft Skills Matched: {', '.join(res['soft_matched']) or 'None'}\n"
                f"Soft Skills Missing: {', '.join(res['soft_missing']) or 'None'}\n\n"
                f"Top Missing Keywords: {', '.join(res['missing']) or 'None'}\n"
                f"Matched Keywords: {', '.join(res['matched']) or 'None'}\n\n"
                f"Improvement Suggestions:\n{clean_tips}\n"
            )
            st.write("Download your full scan report to guide your resume edits:")
            st.download_button(
                "⬇️ Download Full Scan Report (.txt)",
                data=report,
                file_name="resume_match_report.txt",
                mime="text/plain",
            )
