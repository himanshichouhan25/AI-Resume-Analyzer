<div align="center">

# 📄 AI Resume Analyzer

### Instantly analyze your resume against any Job Description — powered by Groq LLMs

**Upload. Compare. Improve.**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=groq&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![Stars](https://img.shields.io/github/stars/himanshichouhan25/AI-Resume-Analyzer?style=for-the-badge&color=purple)
![Forks](https://img.shields.io/github/forks/himanshichouhan25/AI-Resume-Analyzer?style=for-the-badge&color=purple)

</div>

---



## 🧠 Overview

Manually comparing a resume to a job description is slow, subjective, and easy to get wrong — recruiters skim in seconds, and candidates rarely know *why* they got rejected.

**AI Resume Analyzer** solves this by using an LLM to read a resume PDF, extract it into clean structured data, compare it against a pasted Job Description, and return a match score, matched/missing skills, strengths, gaps, and concrete improvement suggestions — all in one click.

**Who it's for:**
- Job seekers who want ATS-style feedback before applying
- Students/freshers tailoring resumes to specific postings
- Recruiters doing a quick first-pass fit check

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **PDF Resume Parsing** | Extracts raw text from an uploaded resume PDF |
| 🤖 **AI Structured Extraction** | Converts messy resume text into a clean `Resume` object (name, email, phone, skills, education, experience) |
| 🎯 **JD Match Scoring** | Compares resume vs Job Description and returns a 0–100 match score |
| ✅ **Matched / ❌ Missing Skills** | Highlights exactly which required skills are present and absent |
| 💪 **Strengths & ⚠️ Gaps** | AI-generated breakdown of what stands out and what's lacking |
| 💡 **Resume Suggestions** | Up to 5 actionable, ATS-friendly improvement tips |
| 🎨 **Streamlit UI** | Clean, wide-layout interface with instant results |

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[👤 User] --> B[📤 Upload Resume PDF + Paste JD]
    B --> C[📄 parser.py: PyPDFLoader]
    C --> D[🧠 Groq LLM: llama-3.3-70b-versatile]
    D --> E[📦 Structured Resume Object - Pydantic]
    E --> F[🎯 matcher.py: JD Matching]
    F --> G[💡 Resume Suggestions]
    G --> H[🎨 Streamlit UI: Results]
```

---

## 📁 Folder Structure

```
Resume-Analyzer/
├── main.py           # Streamlit UI, upload flow, orchestrates parsing + matching
├── parser.py         # PDF text extraction (PyPDFLoader) + LLM resume parsing
├── matcher.py         # JD match scoring + resume improvement suggestions
├── prompts.py         # All LangChain PromptTemplates (parsing, matching, suggestions)
├── models.py          # Pydantic schemas: Resume, JDMatchResult, ResumeSuggestions
├── config.py           # Env config: Groq API key, model name, temperature
├── requirements.txt    # Python dependencies
├── .env                # GROQ_API_KEY (not committed)
└── README.md
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Core language |
| **Streamlit** | Web UI |
| **LangChain** | Prompt orchestration, structured output chains |
| **LangChain-Groq** | Groq LLM integration |
| **Groq (`llama-3.3-70b-versatile`)** | Resume parsing, JD matching, suggestion generation |
| **Pydantic** | Structured, validated data models |
| **PyPDFLoader (langchain-community)** | PDF text extraction |
| **python-dotenv** | Environment variable management |

---

## ⚙️ How It Works

1. **Upload Resume** — user uploads a PDF via Streamlit
2. **Save Temp File** — resume is written to a temporary `.pdf` file
3. **Extract Text** — `PyPDFLoader` reads all pages into raw text
4. **Structured Parsing** — Groq LLM extracts name, email, phone, skills, education, experience into a `Resume` object
5. **Paste Job Description** — user pastes the target JD as plain text
6. **Match Resume to JD** — LLM compares resume vs JD, returning match score, matched/missing skills, strengths, gaps, and a summary
7. **Generate Suggestions** — LLM produces up to 5 actionable resume improvements
8. **Display Results** — all outputs rendered in the Streamlit UI

---

## 🔄 AI Workflow

```mermaid
flowchart LR
    A[PyPDFLoader] --> B[Raw Resume Text]
    B --> C[Prompt Template: resume_prompt]
    C --> D[Groq LLM + Structured Output]
    D --> E[Resume Object]
    E --> F[jd_match_prompt / suggestion_prompt]
    F --> G[JDMatchResult + ResumeSuggestions]
```

Structured output is enforced using `llm.with_structured_output(Model)`, so every LLM call returns a validated Pydantic object — no manual JSON parsing.

---

## 🚀 Installation

```bash
# 1. Clone the repository
git clone https://github.com/himanshichouhan25/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer

# 2. Create a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables (see below)

# 5. Run the app
streamlit run main.py
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get a free key at [console.groq.com](https://console.groq.com).

---


## 📋 Example Usage

**Input:** Resume PDF + pasted Job Description text

**Output:**

```json
{
  "match_score": 78,
  "matched_skills": ["Python", "FastAPI", "SQL"],
  "missing_skills": ["Docker", "Kubernetes"],
  "strengths": ["Strong backend project experience"],
  "gaps": ["No cloud deployment experience mentioned"],
  "summary": "Solid technical fit with a gap in DevOps exposure."
}
```

---

## 🧩 Challenges Faced

- **PDF Parsing Reliability** — resumes come in inconsistent formats/layouts, requiring robust text extraction via `PyPDFLoader`
- **Prompt Engineering** — designing prompts strict enough to prevent the LLM from inventing information not present in the resume
- **Structured Output Enforcement** — ensuring every LLM response maps cleanly to a Pydantic schema
- **Temporary File Handling** — safely writing uploaded PDFs to disk for parsing
- **Error Handling** — validating both resume upload and JD input before triggering expensive LLM calls

---

## 🔮 Future Enhancements

- [ ] ATS compatibility score
- [ ] Interview question generator
- [ ] Cover letter generator
- [ ] Resume ranking (multiple resumes vs one JD)
- [ ] Database to store analysis history
- [ ] User authentication
- [ ] Analytics dashboard
- [ ] Multi-language resume support
- [ ] Docker containerization
- [ ] Cloud deployment (Streamlit Cloud / Render)

> *All items above are planned — not yet implemented.*

---

## 📚 Learning Outcomes

- Building structured LLM output pipelines with LangChain + Pydantic
- Designing precise, hallucination-resistant prompts
- Integrating Groq's low-latency LLM inference into a real application
- Structuring a multi-module Python project (parser / matcher / prompts / models)
- Building interactive data apps with Streamlit

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes
4. Push to your branch
5. Open a Pull Request

---

## 📄 License

This project currently has no license file. Consider adding an [MIT License](https://choosealicense.com/licenses/mit/) to open it up for reuse.

---

## 📬 Contact

**Himanshi Chouhan**

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/himanshichouhan25)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/himanshi-chouhan-69180a339/)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:chouhanhimanshi777@gmail.com)

---

<div align="center">

**⭐ If this project helped you, consider giving it a star!**

Made with 🧠 + ☕ by Himanshi Chouhan

</div>
