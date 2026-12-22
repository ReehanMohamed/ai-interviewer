from typing import Literal
from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    skills: list[str] = []
    education: list[str] = []
    work_experience: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []
    achievements: list[str] = []
    potential_topics: list[str] = []


class InterviewCreate(BaseModel):
    candidate_id: str
    resume_id: str
    mode: Literal["TEXT", "VIDEO"] = "TEXT"
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] = "Intermediate"
    question_limit: int = Field(default=5, ge=1, le=10)


class InterviewResponse(BaseModel):
    id: str
    candidate_id: str
    resume_id: str | None
    mode: str
    difficulty: str
    question_limit: int
    status: str
    current_question_index: int
    started_at: str | None = None
    ended_at: str | None = None


class AnswerRequest(BaseModel):
    question_id: str
    answer: str = Field(min_length=1, max_length=10000)


class TurnResponse(BaseModel):
    id: str
    sequence_number: int
    speaker: str
    content: str
    question_type: str | None = None
    question_id: str | None = None


class InterviewState(BaseModel):
    interview: InterviewResponse
    turns: list[TurnResponse] = []
    current_question: str | None = None
    current_question_id: str | None = None

