from pydantic import BaseModel, Field, ConfigDict


class CategoryScore(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    weight: int = Field(ge=0, le=100)
    score: int = Field(ge=0, le=100)
    feedback: str


class QuestionFeedback(BaseModel):
    question: str
    answer: str
    feedback: str
    improved_answer_outline: str


class EvaluationOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    categories: list[CategoryScore]
    strengths: list[str]
    improvements: list[str]
    recommended_topics: list[str]
    question_feedback: list[QuestionFeedback] = []
    summary: str


class EvaluationReport(BaseModel):
    id: str
    interview_id: str
    overall_score: int
    categories: list[CategoryScore]
    strengths: list[str]
    improvements: list[str]
    recommended_topics: list[str]
    question_feedback: list[QuestionFeedback]
    summary: str
    is_partial: bool
    created_at: str
