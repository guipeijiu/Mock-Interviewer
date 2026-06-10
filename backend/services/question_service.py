from __future__ import annotations

import json
import random
from typing import Any

from backend.config import Settings
from backend.models.interview import InterviewState
from backend.services.llm_client import LLMClient
from backend.services.strategy_service import build_interview_strategy


class QuestionService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)

    def generate(self, session: dict[str, Any]) -> dict[str, Any]:
        session["interview_strategy"] = build_interview_strategy(session)
        if self.settings.deepseek_api_key:
            try:
                question = normalize_question(self.llm.generate_question(session), session)
                if _is_english(session) and _has_cjk(question.get("question", "")):
                    try:
                        repaired = normalize_question(self.llm.rewrite_question_language(session, question, "en"), session)
                        repaired.setdefault("warnings", [])
                        repaired["warnings"] = (repaired.get("warnings") or []) + ["LLM question was repaired to English."]
                        if not _has_cjk(repaired.get("question", "")):
                            return repaired
                    except Exception as repair_exc:
                        question.setdefault("warnings", [])
                        question["warnings"] = (question.get("warnings") or []) + [f"English repair failed: {repair_exc}"]
                    fallback = build_dev_question_en(session)
                    fallback["warnings"] = (question.get("warnings") or []) + ["LLM returned non-English question in English mode; used English fallback after repair failed."]
                    return fallback
                return question
            except Exception as exc:
                question = build_dev_question_en(session) if _is_english(session) else build_dev_question(session)
                question["warnings"] = [f"LLM question generation failed, used local fallback: {exc}"]
                return question
        return build_dev_question_en(session) if _is_english(session) else build_dev_question(session)


def _is_english(session: dict[str, Any]) -> bool:
    return str(session.get("language") or "").lower().startswith("en")


def _has_cjk(value: Any) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in str(value or ""))


def build_dev_question_en(session: dict[str, Any]) -> dict[str, Any]:
    state = InterviewState(**session["state"])
    scenario = session.get("scenario") or "unknown"
    strategy = session.get("interview_strategy") or build_interview_strategy(session)
    target_type = strategy.get("target_question_type") or "experience"
    if state.question_count == 0:
        question_type = "opening"
        question = "Please give me a concise self-introduction and tell me which experience you want me to focus on first."
        expected_points = ["background", "core experience", "target direction", "personal strengths"]
    elif target_type in {"pressure", "evidence_challenge"}:
        question_type = target_type
        question = "Your previous answer was still a bit general. What exactly did you do yourself, and what evidence proves the impact?"
        expected_points = ["personal contribution", "evidence", "team boundary", "reflection"]
    elif target_type in {"technical", "research", "validation_deep_dive"}:
        question_type = target_type
        question = (
            "Let's go deeper: what was your key method or hypothesis, what baseline did you compare against, "
            "and what limitation did you find?"
        )
        expected_points = ["method", "baseline", "metric", "limitation"]
    elif target_type == "scenario":
        question_type = "scenario"
        question = "If the constraints changed, with less time and fewer resources, which part of your solution would you keep first and why?"
        expected_points = ["assumption change", "trade-off", "priority", "backup plan"]
    elif target_type == "motivation":
        question_type = "motivation"
        question = "Why does this direction fit your next step, and what evidence shows that you are prepared for it?"
        expected_points = ["motivation", "fit", "preparation", "future plan"]
    else:
        question_type = "research" if scenario == "academic" else "experience"
        question = "Pick one experience that best represents your ability. What was the problem, what did you do, and what changed because of your work?"
        expected_points = ["problem", "action", "result", "evidence"]
    return {
        "question": question,
        "question_type": question_type,
        "difficulty": min(5, 2 + state.question_count // 3),
        "target_experience_id": None,
        "expected_points": expected_points,
        "reason": "Local English fallback question generation.",
        "state_delta": {
            "pressure": 3 if question_type in {"pressure", "technical", "research", "evidence_challenge"} else 0,
            "interest": 2 if question_type == "experience" else 0,
        },
        "strategy": strategy,
    }


def normalize_question(question: dict[str, Any], session: dict[str, Any]) -> dict[str, Any]:
    state = InterviewState(**session["state"])
    text = _coerce_text(
        question.get("question")
        or question.get("next_question")
        or question.get("content")
        or question.get("text")
        or "请结合你的材料，介绍一段最能体现你能力的经历。"
    )
    question_type = question.get("question_type") or question.get("type") or _infer_question_type(text)
    difficulty = question.get("difficulty") or min(5, 2 + state.question_count // 3)
    expected_points = question.get("expected_points") or question.get("evaluation_points") or []
    if isinstance(expected_points, str):
        expected_points = [expected_points]
    return {
        "question": text,
        "question_type": str(question_type),
        "difficulty": int(difficulty) if str(difficulty).isdigit() else 3,
        "target_experience_id": question.get("target_experience_id"),
        "expected_points": expected_points,
        "reason": question.get("reason") or question.get("rationale") or "",
        "state_delta": question.get("state_delta") or _delta_from_next_state(question.get("next_state"), state),
        "strategy": session.get("interview_strategy") or {},
    }


def _coerce_text(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if value is None:
        return ""
    try:
        return json.dumps(value, ensure_ascii=False)
    except TypeError:
        return str(value)


def _infer_question_type(text: str) -> str:
    if any(word in text for word in ("质疑", "证明", "压力", "不足", "失败")):
        return "pressure"
    if any(word in text for word in ("研究", "实验", "论文", "假设")):
        return "research"
    if any(word in text for word in ("技术", "模型", "算法", "实现", "指标")):
        return "technical"
    return "experience"


def _delta_from_next_state(next_state: dict | None, state: InterviewState) -> dict:
    if not isinstance(next_state, dict):
        return {}
    delta = {}
    for key in ("mood", "pressure", "skepticism", "interest", "strictness", "depth_preference"):
        if key in next_state:
            try:
                delta[key] = int(next_state[key]) - int(getattr(state, key))
            except (TypeError, ValueError):
                pass
    return delta


def build_dev_question(session: dict[str, Any]) -> dict[str, Any]:
    state = InterviewState(**session["state"])
    profile = session.get("profile") or {}
    scenario = session.get("scenario") or profile.get("scenario") or "unknown"
    mode = session.get("mode") or state.mode or "mixed"
    strategy = session.get("interview_strategy") or build_interview_strategy(session)
    target_type = strategy.get("target_question_type") or ""
    blocks = profile.get("experience_blocks") or []

    if state.question_count == 0:
        question = "请先做一个简短的自我介绍，并说明你最希望我关注哪一段经历。"
        question_type = "opening"
        expected_points = ["当前背景", "核心经历", "目标方向", "个人优势"]
    elif mode == "pressure" and state.question_count % 2 == 0:
        question = random.choice(
            [
                "你刚才的回答有些概括。请具体说明哪些工作是你独立完成的，哪些是团队完成的。",
                "如果我质疑这段经历的含金量，你会用哪三个证据证明它体现了你的能力？",
                "请不要泛泛而谈，直接说一个你做错或做得不够好的地方，以及后来怎么修正。",
            ]
        )
        question_type = "pressure"
        expected_points = ["个人贡献", "团队分工", "证据", "反思"]
    elif mode == "deep_dive" or (state.question_count % 3 == 0 and scenario == "academic"):
        question = random.choice(
            [
                "如果把这段经历提升为一个研究问题，核心问题、方法和评价指标分别是什么？",
                "这段经历里最关键的假设是什么？如果假设不成立，你会怎么调整？",
                "请解释你为什么选择这个方法，而不是更简单的 baseline。",
            ]
        )
        question_type = "research" if scenario == "academic" else "technical"
        expected_points = ["问题定义", "方法选择", "实验设计", "评价指标"]
    elif state.question_count % 3 == 0:
        question = random.choice(
            [
                "请讲一个你在项目中遇到的关键困难，以及你是怎么定位和解决它的。",
                "这个项目如果线上效果不好，你会先检查哪三个环节？",
                "请说明你做过哪些对比实验或方案取舍。",
            ]
        )
        question_type = "technical"
        expected_points = ["困难背景", "定位过程", "解决方案", "结果"]
    elif blocks:
        block = blocks[state.question_count % len(blocks)]
        title = block.get("title") or "这段经历"
        question = f"我们具体看一下“{title}”。你在其中承担了什么角色，最终产出了什么可验证结果？"
        question_type = "experience"
        expected_points = ["角色", "方法", "结果", "量化证据"]
    else:
        question = "请选择一段最能体现你能力的经历，说明背景、行动和结果。"
        question_type = "experience"
        expected_points = ["背景", "行动", "结果", "复盘"]

    return {
        "question": question,
        "question_type": question_type,
        "difficulty": min(5, 2 + state.question_count // 3),
        "target_experience_id": None,
        "expected_points": expected_points,
        "reason": "Local fallback question generation.",
        "state_delta": {
            "pressure": 3 if question_type in {"pressure", "technical", "research"} else 0,
            "interest": 2 if question_type == "experience" else 0,
        },
    }
