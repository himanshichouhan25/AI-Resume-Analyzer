from langchain_core.prompts import PromptTemplate


# ==============================
# Resume Parsing Prompt
# ==============================

resume_template = """
You are an expert Resume Parser.

Extract ONLY the information present in the resume.

Return the information according to the Resume schema.

Rules:
- Do not invent information.
- If information is unavailable, return null or empty list.
- Return structured output only.

Resume:

{resume_text}
"""

resume_prompt = PromptTemplate(
    template=resume_template,
    input_variables=["resume_text"]
)


# ==============================
# Resume Matching Prompt
# ==============================

jd_match_template = """
You are an expert HR Recruiter.

Compare the Resume with the Job Description.

Return ONLY information according to the JDMatchResult schema.

Rules:

- Give match score from 0-100.
- Mention matched skills.
- Mention missing skills.
- Mention strengths.
- Mention gaps.
- Give professional summary.
- Do not invent information.

Job Description:

{jd_text}

Resume:

{resume_json}
"""

jd_match_prompt = PromptTemplate(
    template=jd_match_template,
    input_variables=[
        "jd_text",
        "resume_json"
    ]
)


# ==============================
# Resume Suggestions Prompt
# ==============================

suggestion_template = """
You are an expert Resume Reviewer.

Review the candidate's resume against the Job Description.

Return ONLY information according to the ResumeSuggestions schema.

Rules:

- Give maximum 5 suggestions.
- Suggestions should improve ATS score.
- Suggestions should improve recruiter appeal.
- Do not invent experience.
- Suggestions should be actionable.

Job Description:

{jd_text}

Resume:

{resume_json}
"""

suggestion_prompt = PromptTemplate(
    template=suggestion_template,
    input_variables=[
        "jd_text",
        "resume_json"
    ]
)