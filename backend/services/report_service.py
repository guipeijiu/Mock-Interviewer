from __future__ import annotations

from typing import Any

from backend.config import Settings
from backend.services.llm_client import LLMClient


class ReportService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)

    def generate(self, session: dict[str, Any]) -> dict[str, Any]:
        if self.settings.deepseek_api_key:
            language = session.get("language") or "zh"
            system = "You are a mock interview report generator. Output JSON only."
            if str(language).lower().startswith("zh"):
                system = "你是一个模拟面试报告生成器。只输出 JSON。"
            result = self.llm.chat(
                [
                    {"role": "system", "content": system},
                    {"role": "user", "content": _report_prompt(session)},
                ],
                temperature=0.3,
            )
            from backend.services.llm_client import _loads_model_json

            return _loads_model_json(result)
        return build_dev_report(session)


def _report_prompt(session: dict[str, Any]) -> str:
    import json

    return json.dumps(
        {
            "task": "Generate interview report.",
            "language": session.get("language") or "zh",
            "language_rule": "Use English for every user-facing field if language is en; otherwise use Chinese.",
            "schema": {
                "overall_score": 0,
                "summary": "",
                "strengths": [],
                "weaknesses": [],
                "communication": "",
                "technical_or_research_depth": "",
                "pressure_performance": "",
                "next_practice_plan": [],
            },
            "session": session,
        },
        ensure_ascii=False,
    )


def build_dev_report(session: dict[str, Any]) -> dict[str, Any]:
    history = session.get("history") or []
    analyses = [item.get("analysis") for item in history if item.get("analysis")]
    if analyses:
        avg = sum(
            (a.get("clarity", 0) + a.get("depth", 0) + a.get("relevance", 0) + a.get("evidence", 0)) / 4
            for a in analyses
        ) / len(analyses)
    else:
        avg = 0

    weaknesses: list[str] = []
    for analysis in analyses:
        weaknesses.extend(analysis.get("problems") or [])

    if str(session.get("language") or "").lower().startswith("en"):
        return {
            "overall_score": round(avg, 1),
            "summary": "This is a development-mode interview report. Configure DEEPSEEK_API_KEY for a more detailed model-generated report.",
            "strengths": ["The multi-turn interview flow was completed."] if history else [],
            "weaknesses": list(dict.fromkeys(weaknesses))[:6],
            "communication": "Keep answers structured: conclusion first, then supporting details.",
            "technical_or_research_depth": "Add method choices, implementation or experiment details, evaluation metrics, and failure cases.",
            "pressure_performance": "Under pressure, distinguish personal contribution from team contribution more clearly.",
            "next_practice_plan": [
                "Prepare a two-minute self-introduction.",
                "For each core experience, prepare context, action, result, and reflection.",
                "Add measurable evidence for projects or research experiences.",
            ],
        }
    return {
        "overall_score": round(avg, 1),
        "summary": "这是开发模式生成的面试报告。配置 DEEPSEEK_API_KEY 后会使用大模型生成更细致的报告。",
        "strengths": ["已完成多轮问答流程。"] if history else [],
        "weaknesses": list(dict.fromkeys(weaknesses))[:6],
        "communication": "建议回答时保持结构化，先结论后细节。",
        "technical_or_research_depth": "建议补充方法选择、实验/实现过程、评价指标和失败案例。",
        "pressure_performance": "压力问题下需要更明确地区分个人贡献与团队贡献。",
        "next_practice_plan": [
            "准备 2 分钟自我介绍。",
            "为每段核心经历补充背景、行动、结果、反思。",
            "为项目或科研经历补充量化指标和证据。",
        ],
    }
