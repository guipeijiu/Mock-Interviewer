from __future__ import annotations

from pydantic import BaseModel, Field


class ExperienceBlock(BaseModel):
    type: str = "other"
    title: str = ""
    organization: str = ""
    time_range: str = ""
    role: str = ""
    description: str = ""
    methods: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    results: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    possible_questions: list[str] = Field(default_factory=list)
    risk_points: list[str] = Field(default_factory=list)


class ApplicantProfile(BaseModel):
    scenario: str = "unknown"
    identity: dict = Field(default_factory=dict)
    target: dict = Field(default_factory=dict)
    education: list[dict] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    experience_blocks: list[ExperienceBlock] = Field(default_factory=list)
    publications: list[dict] = Field(default_factory=list)
    awards: list[dict] = Field(default_factory=list)
    motivation_clues: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    risk_points: list[str] = Field(default_factory=list)
    interview_focus: list[str] = Field(default_factory=list)
