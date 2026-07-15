# AI Resume Analyzer — Developer Documentation

Internal technical documentation for developers building on or contributing to the AI Resume Analyzer.

---

## 1. Project Purpose

### Problem Statement
Manually comparing a resume against a Job Description (JD) is slow and inconsistent — candidates don't know which skills they're missing, and there's no objective score to act on.

### Project Goals
- Extract structured data from an unstructured resume PDF
- Compare that data against a JD using an LLM
- Return a quantified match score, skill gaps, strengths, and actionable suggestions
- Do all of this through a simple, single-page UI with no manual data entry

### System Overview
A Streamlit app where a user uploads a resume PDF and pastes a JD. The backend extracts PDF text, sends it to a Groq-hosted LLM for structured parsing, then runs two more LLM calls (matching, suggestions) — all constrained to Pydantic schemas so outputs are always valid, typed data.

---

## 2. Application Workflow

```mermaid
flowchart TD
    A[User] --> B[Upload Resume PDF]
    B --> C[Parser]
    C --> D[LLM]
    D --> E[Structured Resume]
    E --> F[Matcher]
    F --> G[Suggestions]
    G --> H[UI]
```

## 3. High-Level Architecture

```mermaid
flowchart LR
    subgraph UI Layer
        A[main.py - Streamlit]
    end
    subgraph Processing Layer
        B[parser.py]
        C[matcher.py]
        D[prompts.py]
    end
    subgraph Data Layer
        E[models.py - Pydantic Schemas]
    end
    subgraph External
        F[Groq LLM API]
    end

    A --> B
    B --> D
    B --> F
    F --> E
    A --> C
    C --> D
    C --> F
```

---

## 4. Folder Structure

```
Resume-Analyzer/
├── main.py           # Streamlit entrypoint — UI, orchestration
├── parser.py         # PDF → text → structured Resume
├── matcher.py         # Resume vs JD → JDMatchResult + ResumeSuggestions
├── prompts.py         # All LLM prompt templates
├── models.py          # Pydantic schemas (single source of truth for data shape)
├── config.py           # Environment/config loading
├── requirements.txt    # Dependency pins
└── .env                # GROQ_API_KEY (untracked)
```

There are no subfolders (`utils/`, `tests/`, `assets/`) yet — everything is flat at the project root. This is fine at current scope; see [Developer Notes](#12-developer-notes) for how to grow it.

---

## 5. Detailed Module Documentation

### 5.1 `main.py`

| | |
|---|---|
| **Purpose** | UI layer and orchestration — the only file that touches Streamlit |
| **Responsibilities** | Render upload widgets, trigger the pipeline, render results |
| **Inputs** | Uploaded PDF (`st.file_uploader`), pasted JD text (`st.text_area`) |
| **Outputs** | Rendered Streamlit components (metrics, success/error/info boxes) |
| **Dependencies** | `streamlit`, `tempfile`, `parser.py`, `matcher.py` |

**Why Streamlit?** It turns a Python script into a web UI with zero frontend code — ideal for an internal/portfolio tool where iteration speed matters more than UI customization.

**Why `tempfile`?** `PyPDFLoader` (used in `parser.py`) reads from a file path, not in-memory bytes. Streamlit's `file_uploader` only gives you a bytes buffer, so the file is written to a temporary path first:

```python
with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
    tmp_file.write(uploaded_file.read())
    pdf_path = tmp_file.name
```

`delete=False` is required — if the file deleted itself immediately, `PyPDFLoader` would fail trying to open it a moment later.

**Flow inside `main.py`:**
1. Validate both inputs exist (`st.error` + `st.stop()` if not) — this is the app's only input validation
2. Write PDF to a temp file
3. Call `load_resume_text()` → `parse_resume()` → `match_resume_to_jd()` → `generate_resume_suggestions()`, in that order, inside a single `st.spinner` block
4. Render results in columns: candidate info, match score, matched/missing skills, strengths/gaps, summary, suggestions

⚠️ **Note:** The temp PDF file is never explicitly deleted after use (`delete=False` with no cleanup call). Minor, but worth fixing — see [Error Handling](#9-error-handling).

---

### 5.2 `parser.py`

| | |
|---|---|
| **Purpose** | Turn a PDF file path into a structured `Resume` object |
| **Responsibilities** | PDF text extraction, LLM client creation, structured resume parsing |
| **Inputs** | `pdf_path: str`, `resume_text: str` |
| **Outputs** | Raw text (`str`), `ChatGroq` instance, `Resume` object |
| **Functions** | `load_resume_text()`, `get_llm()`, `parse_resume()` |
| **Dependencies** | `langchain_community.document_loaders.PyPDFLoader`, `langchain_groq.ChatGroq`, `config.py`, `prompts.py`, `models.py` |

**`load_resume_text(pdf_path)`** — uses `PyPDFLoader` to load all pages, then joins `page_content` from every page with `\n` into one string. No per-page structure is preserved; the LLM sees one flat text blob.

**`get_llm()`** — factory function returning a configured `ChatGroq` client (`api_key`, `model`, `temperature` from `config.py`). Called fresh in both `parser.py` and `matcher.py` rather than sharing a single instance — simple, but means 3 separate LLM client objects are constructed per analysis (see [Developer Notes](#12-developer-notes)).

**`parse_resume(resume_text)`** — the core structured-extraction call:
```python
structured_llm = llm.with_structured_output(Resume)
chain = resume_prompt | structured_llm
result = chain.invoke({"resume_text": resume_text})
```
`with_structured_output(Resume)` tells LangChain to force the LLM's response to conform to the `Resume` Pydantic schema — no manual JSON parsing or regex needed.

**Error handling:** none currently implemented at this layer. A malformed PDF or LLM schema-validation failure will raise an unhandled exception up to Streamlit's default error display.

---

### 5.3 `matcher.py`

| | |
|---|---|
| **Purpose** | Compare a structured `Resume` against a JD and produce actionable feedback |
| **Responsibilities** | JD matching, suggestion generation |
| **Inputs** | `resume: Resume`, `jd_text: str` |
| **Outputs** | `JDMatchResult`, `ResumeSuggestions` |
| **Functions** | `match_resume_to_jd()`, `generate_resume_suggestions()` |
| **Dependencies** | `parser.get_llm`, `prompts.py`, `models.py` |

Both functions follow the identical pattern as `parse_resume`: build an LLM with structured output bound to a target schema, pipe a `PromptTemplate` into it, invoke with the resume (serialized via `resume.model_dump_json()`) and JD text.

- **`match_resume_to_jd`** → binds to `JDMatchResult` → produces match score, matched/missing skills, strengths, gaps, summary
- **`generate_resume_suggestions`** → binds to `ResumeSuggestions` → produces up to 5 improvement suggestions

There is no explicit "skill matching" or "score calculation" logic in Python — **all matching, scoring, strength/gap detection, and summarization is delegated entirely to the LLM** via prompt instructions. `matcher.py` itself contains no business logic beyond wiring the LLM call.

---

### 5.4 `models.py`

Pydantic models are the **contract** between the LLM and the rest of the app — they're what makes `with_structured_output` possible, and they guarantee every downstream field access (`resume.name`, `result.match_score`) is safe and typed.

| Model | Fields | Notes |
|---|---|---|
| `Education` | `degree`, `university`, `year` (all `Optional[str]`) | All optional — LLM often can't find every field |
| `Experience` | `company`, `role`, `duration` (all `Optional[str]`) | Same reasoning |
| `Resume` | `name`, `email`, `phone` (required `str`), `skills`, `education`, `experience` (lists) | Contact fields are required; everything else defaults to empty |
| `JDMatchResult` | `match_score: int` (`ge=0, le=100`), `matched_skills`, `missing_skills`, `strengths`, `gaps`, `summary: str` | `Field(ge=0, le=100)` enforces score bounds at the schema level — invalid scores raise a validation error instead of silently passing through |
| `ResumeSuggestions` | `suggestions: List[str]` | Simple wrapper; "max 5" is enforced only by the prompt, not the schema |

**Why structured output matters here:** without it, every LLM response would need custom JSON parsing with no guarantee of correctness — a missing field or malformed JSON would crash `main.py` at render time. Binding to Pydantic schemas pushes that validation into the LLM call itself.

---

### 5.5 `prompts.py`

Three `PromptTemplate` objects, one per LLM call:

| Prompt | Input Variables | Used In |
|---|---|---|
| `resume_prompt` | `resume_text` | `parser.parse_resume` |
| `jd_match_prompt` | `jd_text`, `resume_json` | `matcher.match_resume_to_jd` |
| `suggestion_prompt` | `jd_text`, `resume_json` | `matcher.generate_resume_suggestions` |

**Why prompts live in a separate file:** keeps `parser.py`/`matcher.py` focused on control flow, makes prompts easy to iterate on and diff in isolation, and avoids duplicating instruction text across functions.

**Prompt engineering decisions worth noting:**
- Every prompt explicitly states *"Do not invent information"* / *"Do not invent experience"* — this is the primary anti-hallucination guard, since there's no post-hoc fact-checking against the source PDF
- Matching and suggestion prompts receive the resume as `resume.model_dump_json()` rather than the original PDF text — the LLM reasons over already-structured data, not raw text, which reduces re-parsing errors
- `suggestion_prompt` caps output at "maximum 5 suggestions" — a soft constraint enforced only through instruction, not schema validation

---

### 5.6 `config.py`

```python
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = "llama-3.3-70b-versatile"
TEMPERATURE = 0
```

- **`GROQ_API_KEY`** loaded via `python-dotenv`'s `load_dotenv()` from a local `.env` file — never hardcoded
- **`MODEL_NAME`** hardcoded to `llama-3.3-70b-versatile` — a single central constant, so switching models means editing one line
- **`TEMPERATURE = 0`** — deterministic output is intentional here: resume parsing and matching are extraction/classification tasks, not creative generation, so low variance across runs is desired

**Security considerations:**
- `.env` must never be committed (should be in `.gitignore`)
- There is currently **no validation that `GROQ_API_KEY` is actually set** before use — if missing, the first LLM call fails with an opaque `ChatGroq`/`groq` client error rather than a clear config error

---

## 6. Execution Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit (main.py)
    participant P as parser.py
    participant L as Groq LLM
    participant M as matcher.py

    U->>S: Upload PDF + paste JD, click Analyze
    S->>S: Write PDF to temp file
    S->>P: load_resume_text(pdf_path)
    P-->>S: raw resume text
    S->>P: parse_resume(resume_text)
    P->>L: resume_prompt + structured_output(Resume)
    L-->>P: Resume object
    P-->>S: Resume object
    S->>M: match_resume_to_jd(resume, jd_text)
    M->>L: jd_match_prompt + structured_output(JDMatchResult)
    L-->>M: JDMatchResult
    M-->>S: JDMatchResult
    S->>M: generate_resume_suggestions(resume, jd_text)
    M->>L: suggestion_prompt + structured_output(ResumeSuggestions)
    L-->>M: ResumeSuggestions
    M-->>S: ResumeSuggestions
    S-->>U: Render candidate info, score, skills, gaps, suggestions
```

---

## 7. AI Pipeline

| Component | Role | Why it's needed |
|---|---|---|
| **Prompt Engineering** (`prompts.py`) | Instructs the LLM what to extract/compare and how to constrain hallucination | Without explicit "do not invent" rules, LLMs readily fabricate plausible-sounding resume details |
| **LangChain** | Provides `PromptTemplate` and the `|` chain syntax, plus `with_structured_output` | Removes boilerplate around prompt formatting and output parsing |
| **Groq** (`llama-3.3-70b-versatile`) | The actual inference engine | Chosen for very low-latency inference, important for a UI where the user is waiting synchronously |
| **Structured Output** | Forces LLM responses into a defined schema | Turns free-text LLM output into safe, typed Python objects |
| **Pydantic** | Defines and validates the schemas | Guarantees type safety and field constraints (e.g. `match_score` bounds) before data reaches the UI |

---

## 8. Data Flow

```
PDF bytes (Streamlit upload)
   → temp file on disk
   → raw text (PyPDFLoader)
   → Resume (Pydantic, via LLM #1)
   → Resume.model_dump_json()
        → JDMatchResult (via LLM #2)
        → ResumeSuggestions (via LLM #3)
   → rendered in Streamlit
```

Data is **never persisted** — nothing is written to a database or file beyond the temporary PDF. Every analysis is stateless and starts from zero on each run.

---

## 9. Error Handling

| Scenario | Current Behavior | Notes |
|---|---|---|
| No resume uploaded | `st.error` + `st.stop()` | Handled |
| Empty JD text | `st.error` + `st.stop()` | Handled (`.strip()` check) |
| Invalid/corrupt PDF | Unhandled — `PyPDFLoader` raises, Streamlit shows a raw traceback | **Gap** |
| Missing `GROQ_API_KEY` | Unhandled — fails inside `ChatGroq`/`groq` client on first call | **Gap** |
| LLM call fails (network/rate limit) | Unhandled — propagates as an unhandled exception | **Gap** |
| LLM returns schema-invalid output | Unhandled — Pydantic validation error propagates | **Gap** |

None of the above gaps have `try/except` handling in the current codebase — this is the single highest-value area to improve (see [Future Improvements](#10-future-improvements)).

---

## 10. Testing

> **Future Work.** No test files (`test_parser.py`, `test_models.py`, `test_matcher.py`, `test_llm.py`, `test_suggestions.py`) currently exist in the repository. This section documents what they *should* cover once added, not what exists today.

| Planned Test File | Would Cover |
|---|---|
| `test_models.py` | Pydantic field constraints (e.g. `match_score` bounds), default factories for optional fields |
| `test_parser.py` | `load_resume_text` against sample PDFs, `parse_resume` output shape (mocking the LLM call) |
| `test_matcher.py` | `match_resume_to_jd` / `generate_resume_suggestions` output shape (mocking the LLM call) |
| `test_llm.py` | `get_llm()` returns a correctly configured `ChatGroq` instance |
| `test_suggestions.py` | Suggestion count stays within the "max 5" rule under various inputs |

---

## 11. Dependencies

Key packages from `requirements.txt` and why they're used:

| Package | Why |
|---|---|
| `streamlit` | Web UI framework |
| `langchain`, `langchain-core`, `langchain-community` | Prompt templates, document loaders, chain composition |
| `langchain-groq` | `ChatGroq` client for Groq-hosted inference |
| `groq` | Underlying Groq SDK used by `langchain-groq` |
| `pydantic`, `pydantic-core` | Schema definition and validation |
| `pypdf` | PDF parsing engine used under the hood by `PyPDFLoader` |
| `python-dotenv` | Loads `GROQ_API_KEY` from `.env` |
| `pandas`, `pyarrow`, `altair`, `pydeck` | Transitive Streamlit dependencies (charting/data support), not directly used in current code |
| `langgraph`, `langgraph-checkpoint`, `langgraph-sdk` | Transitive dependencies of `langchain`; not directly imported anywhere in this codebase |
| `SQLAlchemy` | Transitive dependency (likely pulled in by a langchain sub-package); **no database code exists in the project**|

> Several packages in `requirements.txt` (SQLAlchemy, langgraph, pydeck, etc.) are not directly imported by any module — they're transitive dependencies pulled in by LangChain/Streamlit, not evidence of unbuilt features.

---

## 12. Future Improvements

- [ ] ATS compatibility scoring
- [ ] Cover letter generator
- [ ] Interview question generator
- [ ] User authentication
- [ ] Database for analysis history
- [ ] Analytics dashboard
- [ ] Docker containerization
- [ ] Cloud deployment

---

## 13. Developer Notes

**Adding a new prompt:** define a new `PromptTemplate` in `prompts.py` with its `input_variables`, then reference it from a new or existing function in `parser.py`/`matcher.py`.

**Adding a new model:** add a `BaseModel` subclass in `models.py`. If it's an LLM output schema, bind it via `llm.with_structured_output(YourModel)` next to a matching prompt.

**Supporting DOCX resumes:** swap `PyPDFLoader` for a DOCX-capable loader (e.g. `Docx2txtLoader` from `langchain_community`) inside `load_resume_text`, and branch on file extension in `main.py`'s upload handler.

**Changing the LLM:** update `MODEL_NAME` in `config.py`. To switch providers entirely (e.g. away from Groq), replace `ChatGroq` in `parser.get_llm()` with the target provider's LangChain chat model class — no other file needs to change, since every caller goes through `get_llm()`.

**Reducing LLM client overhead:** `get_llm()` is currently called fresh in `parse_resume`, `match_resume_to_jd`, and `generate_resume_suggestions` — 3 client instances per analysis. Consider caching a single instance (e.g. module-level singleton or `st.cache_resource`) if this becomes a bottleneck.

---

## 14. Architecture Decisions

| Decision | Reasoning |
|---|---|
| **Streamlit over a custom frontend** | Fastest path from Python logic to a usable UI; no separate frontend build needed |
| **LangChain over raw Groq SDK calls** | `PromptTemplate` + `with_structured_output` remove manual prompt string formatting and JSON parsing |
| **Groq over other LLM providers** | Very low inference latency, keeping the synchronous Streamlit flow responsive |
| **Pydantic for every LLM output** | Type-safe, validated data structures instead of raw dicts/strings from the LLM |
| **Structured output over manual JSON parsing** | Removes an entire class of "LLM returned malformed JSON" bugs |

---

## 15. Interview Explanation

**What problem does it solve?**
It automates the tedious, error-prone task of comparing a resume to a job description, giving a quantified score plus concrete gaps and fixes instead of a gut-feel read.

**How does parsing work?**
The PDF is loaded page-by-page with `PyPDFLoader`, all page text is concatenated, and that raw text is sent to an LLM constrained (via Pydantic + `with_structured_output`) to return a `Resume` object — never free text.

**How does matching work?**
The already-structured `Resume` (serialized to JSON) and the raw JD text are passed into a second LLM call bound to the `JDMatchResult` schema. The LLM does all scoring, skill comparison, and gap analysis — there's no separate Python-side matching algorithm.

**How does the AI part work end-to-end?**
Three sequential Groq calls, each with a dedicated prompt and a dedicated Pydantic schema: (1) resume → structured data, (2) structured data + JD → match result, (3) structured data + JD → suggestions.

**Why these technologies?**
Streamlit for fast UI iteration, Groq for low-latency inference in a synchronous UI, LangChain to standardize prompt/output handling, and Pydantic so every LLM response is guaranteed to be well-typed before it reaches the UI layer.

---

## 16. Best Practices Followed

- Clear separation of concerns: UI (`main.py`), parsing (`parser.py`), matching (`matcher.py`), prompts (`prompts.py`), schemas (`models.py`), config (`config.py`)
- No hardcoded secrets — API key loaded from environment via `python-dotenv`
- Structured output enforced at the schema level rather than trusting free-text LLM responses
- Explicit anti-hallucination instructions in every prompt
- Deterministic LLM temperature (`0`) for a task that needs consistency, not creativity

---

## 17. Conclusion

AI Resume Analyzer is a focused, three-stage LLM pipeline (parse → match → suggest) wrapped in a single-page Streamlit UI. Its core strength is treating structured output as a first-class constraint at every LLM call, which keeps the rest of the codebase simple — `main.py` never has to defensively check for malformed AI output because Pydantic already guarantees the shape. The main gaps today are around error handling (no `try/except` around any external call) and testing (no test suite yet); both are natural next steps before adding persistence, auth, or deployment.