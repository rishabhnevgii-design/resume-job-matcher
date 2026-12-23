# 📄 Resume Match & Skill Gap Analyzer

🔗 **[Live Demo](https://rishabh-resume-matcher.streamlit.app/)**

![Resume Match & Skill Gap Analyzer Screenshot](screenshot.png)

A Jobscan-inspired Python + Streamlit web application that compares your resume (`.pdf`, `.docx`, or `.txt`) against any job description to surface keyword coverage, Hard vs. Soft skill gaps, highlighted matches, and live re-scan feedback.

## ✨ Features
- **Jobscan-Style Scorecard:** Displays a circular Match Rate ring alongside 4 audit pillars (**Searchability**, **Hard Skills**, **Soft Skills**, and **Impact & Formatting**).
- **Hard & Soft Skills Comparison Matrix:** Side-by-side frequency table comparing skills in your resume vs. the job post.
- **Color-Highlighted Job Description:** Highlights matched keywords in green and missing keywords directly in red inside the job text.
- **Live Edit & Re-Scan Mode:** Edit your resume text right inside the browser and re-scan in one click to see your score update live.
- **Multi-format Resume Parsing:** Extracts text from PDF (`pypdf`), Word `.docx` (`python-docx`, including tables), and `.txt` files.
- **Weighted Match Scoring:** Combines **65% direct keyword coverage** and **35% TF-IDF cosine similarity** (`scikit-learn`). *(Intended as resume-tailoring guidance, not an official ATS hiring prediction.)*
- **Interactive Charts & Export:** Includes Plotly visualizations, a 1-click Demo Mode, and a downloadable `.txt` analysis report.

## 🛠️ Tech Stack
- **Python 3**
- **Streamlit** — Interactive split-view web UI
- **scikit-learn** — TF-IDF vectorization & cosine similarity
- **Plotly** — Interactive match ring, coverage donut, and frequency charts
- **pypdf** & **python-docx** — Resume text extraction

## 🚀 How to Run Locally
1. Clone this repository:
   ```bash
   git clone https://github.com/rishabhnevgii-design/resume-job-matcher.git
   cd resume-job-matcher
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # Mac / Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   python -m streamlit run app.py
   ```
