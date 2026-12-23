# 📄 Resume Keyword & Job Match Analyzer

🔗 **[Live Demo](https://rishabh-resume-matcher.streamlit.app/)**

A Python + Streamlit web application that compares your resume (`.pdf`, `.docx`, or `.txt`) against a target job description to highlight keyword coverage, technical skill gaps, and actionable improvement suggestions.

## ✨ Features
- **Multi-format Resume Parsing:** Extracts text from PDF (`pypdf`), Word `.docx` (`python-docx`, including tables), and `.txt` files.
- **Weighted Match Scoring:** Combines **65% direct keyword coverage** and **35% TF-IDF cosine similarity** (`scikit-learn`). *(Intended as resume-tailoring guidance, not an official ATS hiring prediction.)*
- **Technical Skills Gap Analysis:** Separates matched and missing technical skills from general keywords.
- **Interactive Visualizations:** Includes a Weighted Match Gauge, Keyword Coverage Donut chart, and Top 10 Job vs. Resume Frequency chart (`Plotly`).
- **Actionable Suggestions & Structure Check:** Provides personalized improvement tips and checks contact info, links, section coverage, and word count.
- **One-Click Demo Mode & Export:** Includes a built-in sample resume + job description for quick demos and lets you download a `.txt` analysis report.

## 🛠️ Tech Stack
- **Python 3**
- **Streamlit** — Interactive web UI
- **scikit-learn** — TF-IDF vectorization & cosine similarity
- **Plotly** — Interactive charts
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
