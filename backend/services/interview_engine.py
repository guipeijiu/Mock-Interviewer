from __future__ import annotations

from backend.config import Settings
from backend.models.interview import InterviewState
from backend.services.llm_client import LLMClient
from backend.services.state_manager import apply_state_delta


def create_initial_state(
    settings: Settings,
    focus: list[str] | None = None,
    min_questions: int | None = None,
    max_questions: int | None = None,
    mode: str | None = None,
    persona: str | None = None,
) -> InterviewState:
    min_count = min_questions or settings.min_interview_questions
    max_count = max_questions or settings.max_interview_questions
    min_count = max(3, min(20, int(min_count)))
    max_count = max(min_count, min(30, int(max_count)))
    mode_value = mode or "mixed"
    persona_value = persona or "tech_lead"
    base = InterviewState(
        min_questions=min_count,
        max_questions=max_count,
        uncovered_focus=focus or [],
        mode=mode_value,
        persona=persona_value,
    )
    data = base.model_dump()
    if mode_value == "pressure":
        data.update({"mood": 50, "pressure": 58, "skepticism": 56, "strictness": 66, "interest": 62})
    elif mode_value == "deep_dive":
        data.update({"mood": 58, "pressure": 42, "skepticism": 46, "strictness": 68, "interest": 76, "depth_preference": 82})
    elif mode_value == "friendly":
        data.update({"mood": 76, "pressure": 24, "skepticism": 30, "strictness": 44, "interest": 78})

    if persona_value == "cold_mentor":
        data["strictness"] = min(80, data["strictness"] + 8)
        data["skepticism"] = min(75, data["skepticism"] + 6)
        data["mood"] = max(25, data["mood"] - 8)
    elif persona_value == "pressure_hr":
        data["pressure"] = min(75, data["pressure"] + 10)
        data["skepticism"] = min(75, data["skepticism"] + 4)
    elif persona_value == "friendly_senior":
        data["mood"] = min(90, data["mood"] + 10)
        data["interest"] = min(95, data["interest"] + 6)
        data["pressure"] = max(10, data["pressure"] - 8)
    return InterviewState(**data)


class InterviewEngine:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def next_question(self, session: dict) -> dict:
        question = self.llm.generate_question(session)
        state = InterviewState(**session["state"])
        state.question_count += 1
        state_delta = question.get("state_delta") or {}
        state = apply_state_delta(state, state_delta)
        question["state"] = state.model_dump()
        return question

    def analyze_answer(self, session: dict, answer_text: str) -> dict:
        analysis = self.llm.analyze_answer(session, answer_text)
        state = InterviewState(**session["state"])
        state = apply_state_delta(state, analysis.get("state_delta") or {})
        analysis["state"] = state.model_dump()
        return analysis
