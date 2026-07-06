"""Data models for interview sessions.

This module contains only Pydantic models used to represent interview
questions, answer evaluations, and full interview session state.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class InterviewQuestion(BaseModel):
    """A single interview question generated for a role."""

    id: int
    question: str


class AnswerEvaluation(BaseModel):
    """Structured evaluation for one candidate answer."""

    question_id: int
    score: float = Field(ge=0.0, le=10.0)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    ideal_answer: str


class CandidateAnswer(BaseModel):
    """A candidate's response to a single interview question."""

    question_id: int
    answer: str
    

class InterviewSession(BaseModel):
    """Complete state for a candidate interview session."""

    candidate_name: str
    role: str
    questions: list[InterviewQuestion] = Field(default_factory=list)
    answers: list[CandidateAnswer] = Field(default_factory=list)
    evaluations: list[AnswerEvaluation] = Field(default_factory=list)
    overall_score: float = 0.0
    recommendation: str = ""
    created_at: datetime = Field(default_factory=datetime.now)

