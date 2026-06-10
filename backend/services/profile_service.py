from __future__ import annotations

import re
from typing import Any

from backend.config import Settings
from backend.services.llm_client import LLMClient


class ProfileService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)

    def extract(self, material_text: str, scenario: str | None = None) -> dict[str, Any]:
        dev_profile = build_dev_profile(material_text, scenario=scenario)
        if self.settings.deepseek_api_key:
            try:
                return normalize_profile(self.llm.extract_profile(material_text, scenario=scenario), dev_profile)
            except Exception as exc:
                dev_profile.setdefault("risk_points", []).append(f"LLM profile extraction failed, used local fallback: {exc}")
                return dev_profile
        return dev_profile


def normalize_profile(profile: dict[str, Any], fallback: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(fallback)
    for key in (
        "scenario",
        "identity",
        "target",
        "education",
        "skills",
        "experience_blocks",
        "publications",
        "awards",
        "motivation_clues",
        "strengths",
        "risk_points",
        "interview_focus",
    ):
        value = profile.get(key)
        if value not in (None, "", [], {}):
            normalized[key] = value

    if not normalized.get("experience_blocks"):
        normalized["experience_blocks"] = fallback.get("experience_blocks", [])
    if not normalized.get("interview_focus"):
        normalized["interview_focus"] = fallback.get("interview_focus", [])
    if not normalized.get("skills"):
        normalized["skills"] = fallback.get("skills", [])
    return normalized


def build_dev_profile(material_text: str, scenario: str | None = None) -> dict[str, Any]:
    lines = [line.strip() for line in material_text.splitlines() if line.strip()]
    text = "\n".join(lines)
    keywords = _extract_keywords(text)
    blocks = _extract_blocks(lines, keywords)

    return {
        "scenario": scenario or "unknown",
        "identity": {
            "name": lines[0] if lines else "",
            "current_status": "",
            "contact": "",
        },
        "target": {
            "title": "",
            "field": _guess_field(keywords),
            "organization_type": "",
        },
        "education": [],
        "skills": keywords[:12],
        "experience_blocks": blocks,
        "publications": [],
        "awards": [],
        "motivation_clues": [],
        "strengths": _dev_strengths(keywords),
        "risk_points": ["开发模式画像为规则抽取，正式效果需要配置 DEEPSEEK_API_KEY。"],
        "interview_focus": _interview_focus(blocks, keywords, scenario),
    }


def _extract_keywords(text: str) -> list[str]:
    candidates = [
        "Python",
        "Java",
        "C++",
        "PyTorch",
        "TensorFlow",
        "NLP",
        "BERT",
        "Transformer",
        "LLM",
        "OCR",
        "FastAPI",
        "React",
        "SQL",
        "机器学习",
        "深度学习",
        "自然语言处理",
        "文本分类",
        "信息抽取",
        "科研",
        "论文",
        "项目",
        "实习",
    ]
    found = [item for item in candidates if item.lower() in text.lower()]
    extra = re.findall(r"[A-Za-z][A-Za-z0-9_+#.-]{1,24}", text)
    for item in extra:
        if item not in found:
            found.append(item)
    return found[:20]


def _extract_blocks(lines: list[str], keywords: list[str]) -> list[dict[str, Any]]:
    marker_words = ("项目", "科研", "研究", "实习", "论文", "竞赛", "课程")
    blocks: list[dict[str, Any]] = []
    for index, line in enumerate(lines):
        if any(word in line for word in marker_words):
            description = line
            if index + 1 < len(lines):
                description += "\n" + lines[index + 1]
            blocks.append(
                {
                    "type": _guess_block_type(line),
                    "title": line[:60],
                    "organization": "",
                    "time_range": "",
                    "role": "",
                    "description": description,
                    "methods": [],
                    "tools": keywords[:6],
                    "results": [],
                    "keywords": keywords[:8],
                    "evidence": [],
                    "possible_questions": [
                        "你在这段经历中的核心贡献是什么？",
                        "这个经历最终如何评价效果或成果？",
                    ],
                    "risk_points": ["需要补充量化结果、个人贡献和技术细节。"],
                }
            )
        if len(blocks) >= 5:
            break

    if not blocks:
        blocks.append(
            {
                "type": "other",
                "title": "个人材料主要经历",
                "organization": "",
                "time_range": "",
                "role": "",
                "description": "\n".join(lines[:8]),
                "methods": [],
                "tools": keywords[:6],
                "results": [],
                "keywords": keywords[:8],
                "evidence": [],
                "possible_questions": ["请概括你材料中最能代表能力的一段经历。"],
                "risk_points": ["材料结构不明显，需要进一步追问澄清。"],
            }
        )
    return blocks


def _guess_block_type(line: str) -> str:
    if any(word in line for word in ("科研", "研究", "论文")):
        return "research"
    if "实习" in line:
        return "internship"
    if "竞赛" in line:
        return "competition"
    if "课程" in line:
        return "course"
    if "项目" in line:
        return "project"
    return "other"


def _guess_field(keywords: list[str]) -> str:
    if any(item in keywords for item in ("NLP", "自然语言处理", "BERT", "Transformer", "LLM")):
        return "自然语言处理"
    if any(item in keywords for item in ("机器学习", "深度学习", "PyTorch", "TensorFlow")):
        return "人工智能"
    return ""


def _dev_strengths(keywords: list[str]) -> list[str]:
    strengths = []
    if keywords:
        strengths.append("材料中出现了可追问的技能关键词。")
    strengths.append("可以围绕经历、方法、结果和动机展开模拟面试。")
    return strengths


def _interview_focus(blocks: list[dict[str, Any]], keywords: list[str], scenario: str | None) -> list[str]:
    focus = ["自我介绍", "核心经历深挖", "动机与匹配度"]
    if scenario == "academic":
        focus.extend(["科研问题意识", "研究方法与实验设计"])
    elif scenario == "job":
        focus.extend(["岗位技能匹配", "项目落地与协作"])
    if keywords:
        focus.append("技术关键词：" + "、".join(keywords[:5]))
    if blocks:
        focus.append("经历真实性与个人贡献")
    return focus
