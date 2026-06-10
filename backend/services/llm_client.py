from __future__ import annotations

import json
from typing import Any
from urllib import error, request

from backend.config import Settings


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.7) -> dict[str, Any]:
        provider = self.settings.llm_provider.lower()
        if provider == "deepseek":
            return self._deepseek_chat(messages, temperature)
        if provider == "minimax":
            return self._minimax_chat(messages, temperature)
        raise ValueError(f"Only deepseek/minimax are supported, got LLM_PROVIDER={provider}")

    def _deepseek_chat(self, messages: list[dict[str, str]], temperature: float) -> dict[str, Any]:
        if not self.settings.deepseek_api_key:
            raise ValueError("Missing DEEPSEEK_API_KEY in .env.")

        url = self.settings.deepseek_base_url.rstrip("/") + "/chat/completions"
        payload = {"model": self.settings.deepseek_model, "messages": messages, "temperature": temperature}
        req = request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.deepseek_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"DeepSeek HTTP {exc.code}: {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"DeepSeek request failed: {exc}") from exc

    def _minimax_chat(self, messages: list[dict[str, str]], temperature: float) -> dict[str, Any]:
        if not self.settings.minimax_api_key:
            raise ValueError("Missing MINIMAX_API_KEY in .env.")

        url = self.settings.minimax_base_url.rstrip("/") + "/chat/completions"
        payload = {"model": self.settings.minimax_text_model, "messages": messages, "temperature": temperature}
        req = request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.minimax_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"MiniMax HTTP {exc.code}: {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"MiniMax request failed: {exc}") from exc

    def extract_profile(self, material_text: str, scenario: str | None = None) -> dict[str, Any]:
        system = (
            "你是一个严谨的面试材料分析助手。请从用户材料中抽取通用申请者画像。"
            "求职项目经历、升学科研经历、课程项目、实习、论文、竞赛都统一整理为 experience_blocks。"
            "字段不要限制太死，允许保留原材料中的非标准经历。只输出 JSON，不要输出 Markdown。"
        )
        user = {
            "scenario": scenario or "unknown",
            "schema": {
                "scenario": "job | academic | unknown",
                "identity": {},
                "target": {},
                "education": [],
                "skills": [],
                "experience_blocks": [],
                "publications": [],
                "awards": [],
                "motivation_clues": [],
                "strengths": [],
                "risk_points": [],
                "interview_focus": [],
            },
            "material_text": material_text[:24000],
        }
        if str(session.get("language") or "").lower().startswith("en"):
            system = (
                "You are a realistic English-speaking mock interviewer. Generate the next interview question based on "
                "the applicant profile, previous Q&A history, interview scenario, training mode, interviewer persona, "
                "interviewer state, and session.interview_strategy. "
                "Hard language rule: every user-facing field in your JSON output MUST be English. Do not output Chinese. "
                "Follow session.interview_strategy first: target_question_type is the required question type, tone is the speaking style, "
                "must_ask lists points that must be covered, preferred_answer describes the expected answer shape, and avoid lists things not to repeat. "
                "Interpret state scores strictly: higher mood/interest is favorable to the candidate; higher pressure/skepticism/strictness is unfavorable; "
                "higher depth_preference means more technical or research depth. "
                "Reward events must affect the next question: after vague_warning, challenge evidence and personal contribution; after evidence_crit, ask about reproducibility, baseline, and credibility; "
                "after logic_combo, upgrade to transfer or counterfactual questions; after pressure_break, ask about reflection and stability. "
                "Keep the question natural, like one real interviewer sentence, not a checklist. It may be sharp but must not be insulting. "
                "Output JSON only with these fields: question, question_type, difficulty, expected_points, reason, state_delta. "
                "question_type should match session.interview_strategy.target_question_type unless there is a clear reason. "
                "Each state_delta value must be between -4 and 4."
            )
        result = self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(user, ensure_ascii=False)},
            ],
            temperature=0.2,
        )
        return _loads_model_json(result)

    def rewrite_question_language(self, session: dict[str, Any], question: dict[str, Any], language: str) -> dict[str, Any]:
        if not str(language or "").lower().startswith("en"):
            return question
        system = (
            "You are a strict language repair tool for an English mock interview system. "
            "Rewrite the provided question JSON so every user-facing field is English. "
            "Preserve the original meaning, candidate-specific details, question_type, difficulty, target_experience_id, and state_delta. "
            "Do not invent new facts. Output JSON only with fields: question, question_type, difficulty, target_experience_id, expected_points, reason, state_delta."
        )
        payload = {
            "language": language,
            "session_context": {
                "scenario": session.get("scenario"),
                "target_hint": session.get("target_hint"),
                "interview_strategy": session.get("interview_strategy"),
            },
            "question": question,
        }
        result = self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            temperature=0.1,
        )
        return _loads_model_json(result)

    def generate_question(self, session: dict[str, Any]) -> dict[str, Any]:
        system = (
            "你是一个有真实面试风格的模拟面试官。根据申请者画像、历史问答、面试场景、训练模式、"
            "面试官人格、面试官状态和 session.interview_strategy 生成下一问。"
            "必须优先遵守 session.interview_strategy：target_question_type 是下一题题型，tone 是语气，"
            "must_ask 是本题必须覆盖点，preferred_answer 是你期待的回答形态，avoid 是禁止重复或泛泛追问。"
            "状态分数含义必须严格理解：mood/interest 越高越利好候选人；pressure/skepticism/strictness 越高越不利候选人；"
            "depth_preference 越高越偏技术或科研深挖。"
            "奖励事件必须影响下一问：vague_warning 后追证据和个人贡献；evidence_crit 后追可复现性、baseline、可信度；"
            "logic_combo 后升级迁移或反事实问题；pressure_break 后追复盘和稳定性。"
            "必须保证问题多样性，避免连续问同一类问题。可选题型包括 opening、experience、technical、research、"
            "motivation、pressure、scenario、reflection、closing、evidence_challenge、validation_deep_dive。"
            "求职场景覆盖项目贡献、技术细节、工程落地、团队协作、压力追问、岗位动机。"
            "升学场景覆盖科研问题意识、方法选择、实验设计、论文/项目细节、导师匹配、压力追问。"
            "问题要像真人面试官一句话问出，不要写成清单；可以尖锐但不要羞辱。"
            "输出 JSON，字段必须包含：question、question_type、difficulty、expected_points、reason、state_delta。"
            "question_type 必须尽量等于 session.interview_strategy.target_question_type；如果偏离，reason 中说明原因。"
            "state_delta 的每个值控制在 -4 到 4。"
            "如果 session.language 是 en 或 English，question、expected_points、reason 必须全部使用英文；否则使用中文。"
        )
        result = self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(session, ensure_ascii=False)},
            ],
            temperature=0.8,
        )
        return _loads_model_json(result)

    def analyze_answer(self, session: dict[str, Any], answer_text: str) -> dict[str, Any]:
        system = (
            "你是一个模拟面试回答分析器。请评价回答质量，并给出面试官状态变化。只输出 JSON。"
            "评分字段 clarity、depth、relevance、evidence、confidence 使用 0-10 分。"
            "state_delta 每项控制在 -4 到 4，字段包括 mood、pressure、skepticism、interest、strictness、depth_preference。"
            "mood/interest 代表面试官对回答的即时认可和兴趣，不是难度。回答有结构、有证据、有个人贡献时，应提升 mood/interest，并降低 skepticism。"
            "pressure/strictness 可以因追问策略上升，但不要把每个普通不足都处理成全面负反馈。"
            "返回 JSON 字段：clarity、depth、relevance、evidence、confidence、problems、good_points、suggested_improvement、sample_answer、should_follow_up、state_delta。"
            "sample_answer 必须给出一段可直接模仿的中文样板回答，保持候选人第一人称口吻，不要捏造具体数字；没有材料时用占位表达如“提升了约 X%”。"
            "如果 session.language 是 en 或 English，problems、good_points、suggested_improvement、sample_answer 必须全部使用英文，并用第一人称英文口吻给出 sample_answer。"
        )
        payload = {"session": session, "answer_text": answer_text}
        result = self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            temperature=0.3,
        )
        return _loads_model_json(result)

    def correct_transcript(self, session: dict[str, Any], raw_text: str, normalized_text: str) -> dict[str, Any]:
        system = (
            "你是一个中文语音转写纠错器，服务于求职/升学模拟面试。"
            "你只能修正明显的 ASR 识别错误、同音错词、专业术语错词和简繁/标点问题。"
            "不要润色表达，不要补充新信息，不要改变说话人的口语风格，不要把不确定内容改成确定事实。"
            "如果无法判断，就保留原文。只输出 JSON。"
            "如果 session.language 是 en 或 English，请按英文面试转写纠错，不要做中文术语替换。"
        )
        latest_question = ""
        for item in reversed(session.get("history") or []):
            question = item.get("question")
            if isinstance(question, dict) and question.get("question"):
                latest_question = question["question"]
                break

        profile = session.get("profile") or {}
        context = {
            "scenario": session.get("scenario"),
            "target_hint": session.get("target_hint"),
            "latest_question": latest_question,
            "profile_keywords": {
                "skills": profile.get("skills", [])[:30],
                "interview_focus": profile.get("interview_focus", [])[:20],
                "experience_blocks": [
                    {
                        "title": block.get("title", ""),
                        "description": block.get("description", "")[:500],
                        "keywords": block.get("keywords", [])[:12],
                        "tools": block.get("tools", [])[:12],
                    }
                    for block in (profile.get("experience_blocks") or [])[:5]
                    if isinstance(block, dict)
                ],
            },
            "raw_asr_text": raw_text,
            "locally_normalized_text": normalized_text,
            "output_schema": {
                "corrected_text": "纠错后的文本。必须保持原意和口语风格。",
                "changed_terms": [{"from": "错词", "to": "改为", "reason": "极简原因"}],
                "confidence": "0-1",
            },
        }
        result = self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
            ],
            temperature=0.1,
        )
        return _loads_model_json(result)


def _loads_model_json(response: dict[str, Any]) -> dict[str, Any]:
    content = response["choices"][0]["message"]["content"]
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
