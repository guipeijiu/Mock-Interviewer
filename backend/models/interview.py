from __future__ import annotations

from pydantic import BaseModel, Field


class InterviewState(BaseModel):
    mood: int = 60
    pressure: int = 35
    skepticism: int = 40
    interest: int = 70
    strictness: int = 55
    depth_preference: int = 65
    question_count: int = 0
    min_questions: int = 8
    max_questions: int = 15
    stage: str = "opening"
    covered_topics: list[str] = Field(default_factory=list)
    uncovered_focus: list[str] = Field(default_factory=list)
    mode: str = "mixed"
    persona: str = "tech_lead"


class QuestionResult(BaseModel):
    question: str
    question_type: str
    difficulty: int = 3
    target_experience_id: str | None = None
    expected_points: list[str] = Field(default_factory=list)
    reason: str = ""
    state_delta: dict = Field(default_factory=dict)


class AnswerAnalysis(BaseModel):
    clarity: int = 0
    depth: int = 0
    relevance: int = 0
    evidence: int = 0
    confidence: int = 0
    problems: list[str] = Field(default_factory=list)
    good_points: list[str] = Field(default_factory=list)
    suggested_improvement: str = ""
    should_follow_up: bool = True
    state_delta: dict = Field(default_factory=dict)
