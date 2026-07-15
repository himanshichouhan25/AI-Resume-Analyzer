from parser import get_llm

from prompts import (
    jd_match_prompt,
    suggestion_prompt
)

from models import (
    Resume,
    JDMatchResult,
    ResumeSuggestions
)


def match_resume_to_jd(
    resume: Resume,
    jd_text: str
) -> JDMatchResult:

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        JDMatchResult
    )

    chain = jd_match_prompt | structured_llm

    result = chain.invoke(
        {
            "jd_text": jd_text,
            "resume_json": resume.model_dump_json(indent=2)
        }
    )

    return result


def generate_resume_suggestions(
    resume: Resume,
    jd_text: str
) -> ResumeSuggestions:

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        ResumeSuggestions
    )

    chain = suggestion_prompt | structured_llm

    result = chain.invoke(
        {
            "jd_text": jd_text,
            "resume_json": resume.model_dump_json(indent=2)
        }
    )

    return result