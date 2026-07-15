from typing import List, Optional
from pydantic import BaseModel, Field


class Education(BaseModel):
    degree: Optional[str] = None
    university: Optional[str] = None
    year: Optional[str] = None


class Experience(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    duration: Optional[str] = None


class Resume(BaseModel):
    name: str
    email: str
    phone: str

    skills: List[str] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)


class JDMatchResult(BaseModel):
    match_score: int = Field(
        ge=0,
        le=100,
        description="Overall resume match score"
    )

    matched_skills: List[str] = Field(default_factory=list)

    missing_skills: List[str] = Field(default_factory=list)

    strengths: List[str] = Field(default_factory=list)

    gaps: List[str] = Field(default_factory=list)

    summary: str


class ResumeSuggestions(BaseModel):
    suggestions: List[str] = Field(
        default_factory=list,
        description="Suggestions to improve the resume"
    )