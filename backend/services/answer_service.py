from __future__ import annotations

from typing import Any

from backend.config import Settings
from backend.services.llm_client import LLMClient


class AnswerService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)

    def analyze(self, session: dict[str, Any], answer_text: str) -> dict[str, Any]:
        if self.settings.deepseek_api_key:
            try:
                return normalize_analysis(self.llm.analyze_answer(session, answer_text), answer_text, session.get("language"))
            except Exception as exc:
                analysis = build_dev_analysis(answer_text, language=session.get("language"))
                analysis.setdefault("problems", []).append(f"LLM answer analysis failed, used local fallback: {exc}")
                return analysis
        return build_dev_analysis(answer_text, language=session.get("language"))


def normalize_analysis(analysis: dict[str, Any], answer_text: str, language: str | None = None) -> dict[str, Any]:
    if all(key in analysis for key in ("clarity", "depth", "relevance", "evidence", "confidence")):
        analysis.setdefault("sample_answer", _sample_answer(language))
        return analysis

    evaluation = analysis.get("evaluation") or {}
    score = evaluation.get("score")
    if isinstance(score, (int, float)):
        base = max(0, min(10, round(score / 10)))
    else:
        base = build_dev_analysis(answer_text)["clarity"]

    weaknesses = evaluation.get("weaknesses") or analysis.get("weaknesses") or []
    strengths = evaluation.get("strengths") or analysis.get("strengths") or []
    if isinstance(weaknesses, str):
        weaknesses = [weaknesses]
    if isinstance(strengths, str):
        strengths = [strengths]

    state_delta = analysis.get("state_delta")
    if not state_delta and isinstance(analysis.get("state_update"), dict):
        state_delta = {}

    return {
        "clarity": base,
        "depth": base,
        "relevance": base,
        "evidence": max(3, base - 1),
        "confidence": base,
        "problems": weaknesses,
        "good_points": strengths,
        "suggested_improvement": evaluation.get("comment") or analysis.get("suggested_improvement") or "",
        "sample_answer": analysis.get("sample_answer") or analysis.get("answer_example") or analysis.get("example_answer") or _sample_answer(language),
        "should_follow_up": bool(weaknesses),
        "state_delta": state_delta or build_dev_analysis(answer_text)["state_delta"],
    }


def build_dev_analysis(answer_text: str, language: str | None = None) -> dict[str, Any]:
    length = len(answer_text.strip())
    has_number = any(ch.isdigit() for ch in answer_text)
    has_method = any(word in answer_text for word in ("方法", "模型", "实验", "指标", "结果", "优化", "分析"))

    clarity = 7 if length >= 80 else 5 if length >= 30 else 3
    depth = 7 if has_method and length >= 80 else 5 if has_method else 3
    evidence = 7 if has_number else 4
    relevance = 6 if length >= 30 else 3
    confidence = 6 if length >= 50 else 4

    problems = []
    if length < 50:
        problems.append("回答偏短，信息量不足。")
    if not has_number:
        problems.append("缺少量化结果或可验证证据。")
    if not has_method:
        problems.append("缺少方法、过程或技术细节。")

    return {
        "clarity": clarity,
        "depth": depth,
        "relevance": relevance,
        "evidence": evidence,
        "confidence": confidence,
        "problems": problems,
        "good_points": ["回答已进入可分析流程。"] if length else [],
        "suggested_improvement": "建议按背景、行动、结果、反思的顺序回答，并补充个人贡献和量化证据。",
        "sample_answer": _sample_answer(language),
        "should_follow_up": bool(problems),
        "state_delta": {
            "mood": 2 if not problems else -2,
            "pressure": 5 if problems else -2,
            "skepticism": 4 if not has_number else -1,
            "interest": 2 if has_method else 0,
            "strictness": 1 if problems else 0,
            "depth_preference": 2 if has_method else 1,
        },
    }


def _sample_answer(language: str | None = None) -> str:
    if str(language or "").lower().startswith("en"):
        return (
            "I would structure this experience around the context, my actions, and the result. "
            "The problem was clearly defined, and my main contribution was designing, implementing, and validating the solution rather than only discussing it. "
            "I first set up a baseline, then compared the key module with alternative approaches, and finally used X experiments or an approximate X% improvement to support the result. "
            "If I did it again, I would add ablation studies and failure cases earlier to make the conclusion more convincing."
        )
    return (
        "我会先把这段经历拆成背景、我的动作和结果三部分。背景是当时要解决一个明确问题；"
        "我主要负责其中的方案设计、实现和验证，而不是只参与讨论。具体做法上，我先确定 baseline，"
        "再对关键模块做对比实验，并记录指标变化。最后结果可以用 X 个实验、约 X% 的提升或一个可复现产物来证明。"
        "如果重来一次，我会更早补充消融实验和失败案例，让结论更可信。"
    )
