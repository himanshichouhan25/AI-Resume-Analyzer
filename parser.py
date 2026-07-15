from langchain_community.document_loaders import PyPDFLoader
from langchain_groq import ChatGroq

from config import (
    GROQ_API_KEY,
    MODEL_NAME,
    TEMPERATURE
)

from prompts import resume_prompt
from models import Resume


def load_resume_text(pdf_path: str) -> str:
    """
    Load a PDF resume and return its text.
    """
    loader = PyPDFLoader(pdf_path)

    docs = loader.load()

    resume_text = "\n".join(
        doc.page_content
        for doc in docs
    )

    return resume_text


def get_llm() -> ChatGroq:
    """
    Create and return the Groq LLM.
    """
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=MODEL_NAME,
        temperature=TEMPERATURE
    )


def parse_resume(resume_text: str) -> Resume:
    """
    Parse resume text into a structured Resume object.
    """

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        Resume
    )

    chain = resume_prompt | structured_llm

    result: Resume = chain.invoke(
        {
            "resume_text": resume_text
        }
    )

    return result