import json

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.profile_service import ProfileService
from backend.services.question_service import QuestionService
from backend.services.interview_engine import create_initial_state


def main() -> None:
    settings = load_settings()
    text = open("samples/sample_material.txt", encoding="utf-8-sig").read()
    profile = ProfileService(settings).extract(text, scenario="job")
    state = create_initial_state(settings, focus=profile.get("interview_focus") or [])
    session = {
        "session_id": "manual",
        "scenario": "job",
        "target_hint": "研究生申请",
        "profile": profile,
        "state": state.model_dump(),
        "history": [],
        "finished": False,
    }
    question = QuestionService(settings).generate(session)
    print(json.dumps(question, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
