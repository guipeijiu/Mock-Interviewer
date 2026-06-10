from __future__ import annotations

from backend.models.interview import InterviewState


STATE_KEYS = {
    "mood",
    "pressure",
    "skepticism",
    "interest",
    "strictness",
    "depth_preference",
}

STATE_LIMITS = {
    "mood": (25, 90),
    "pressure": (10, 75),
    "skepticism": (10, 75),
    "interest": (20, 95),
    "strictness": (20, 80),
    "depth_preference": (20, 90),
}

MAX_DELTA_PER_TURN = {
    "mood": 6,
    "pressure": 6,
    "skepticism": 6,
    "interest": 6,
    "strictness": 5,
    "depth_preference": 5,
}


def apply_state_delta(state: InterviewState, delta: dict) -> InterviewState:
    data = state.model_dump()
    for key, value in delta.items():
        if key not in STATE_KEYS:
            continue
        try:
            raw_delta = int(value)
        except (TypeError, ValueError):
            continue

        max_delta = MAX_DELTA_PER_TURN.get(key, 6)
        bounded_delta = max(-max_delta, min(max_delta, raw_delta))
        next_value = int(data[key]) + bounded_delta
        lower, upper = STATE_LIMITS.get(key, (0, 100))
        data[key] = max(lower, min(upper, next_value))
    return InterviewState(**data)


def can_finish(state: InterviewState) -> bool:
    if state.question_count < state.min_questions:
        return False
    return True


def should_auto_continue(state: InterviewState) -> bool:
    if state.question_count < state.min_questions:
        return True
    return False
