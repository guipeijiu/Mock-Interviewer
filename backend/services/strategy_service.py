from __future__ import annotations

from collections import Counter
from typing import Any

from backend.models.interview import InterviewState


QUESTION_LABELS = {
    "opening": "开场校准",
    "experience": "经历贡献",
    "technical": "技术细节",
    "research": "科研深挖",
    "motivation": "动机匹配",
    "pressure": "压力质疑",
    "scenario": "情景迁移",
    "reflection": "复盘反思",
    "closing": "收尾确认",
    "evidence_challenge": "证据挑战",
    "validation_deep_dive": "可信度深挖",
}


def build_interview_strategy(session: dict[str, Any]) -> dict[str, Any]:
    state = InterviewState(**session["state"])
    scenario = session.get("scenario") or "unknown"
    mode = session.get("mode") or state.mode or "mixed"
    persona = session.get("persona") or state.persona or "tech_lead"
    recent_types = _recent_question_types(session)
    recent_rewards = _recent_rewards(session)
    reward_ids = [item.get("id") for item in recent_rewards if item.get("id")]

    target_type, reason = _target_question_type(state, scenario, mode, reward_ids, recent_types)
    if target_type in recent_types[-2:] and state.question_count > 1:
        target_type = _alternate_type(target_type, scenario, mode, recent_types)
        reason += "；为避免连续同类问题，切换相邻题型"

    tone = _tone(state, mode, persona)
    return {
        "state_interpretation": _state_interpretation(state),
        "recent_question_types": recent_types[-5:],
        "recent_reward_events": recent_rewards[-3:],
        "target_question_type": target_type,
        "target_question_label": QUESTION_LABELS.get(target_type, target_type),
        "strategy_reason": reason,
        "tone": tone,
        "must_ask": _must_ask(target_type, scenario, state, reward_ids),
        "preferred_answer": _preferred_answer(target_type, scenario, mode),
        "avoid": _avoid(recent_types, reward_ids),
        "difficulty_guidance": _difficulty_guidance(state, reward_ids),
        "state_rules": {
            "mood": "越高代表面试官越认可回答；高时可以追更高阶问题，低时先要求澄清。",
            "interest": "越高代表越想深挖该经历；高时优先追问细节、复现、迁移。",
            "pressure": "越高代表压迫感越强；高时问题更短、更直接，但不能羞辱。",
            "skepticism": "越高代表怀疑真实性或含金量；高时必须要求证据、边界和个人贡献。",
            "strictness": "越高代表评分标准更硬；高时必须要求指标、baseline、失败案例或取舍。",
            "depth_preference": "越高代表偏好技术/科研纵深；高时减少泛泛动机题。",
        },
    }


def _state_interpretation(state: InterviewState) -> dict[str, str]:
    return {
        "mood": _level(state.mood, good_high=True, low="不认可/不耐烦", mid="中性观望", high="认可/愿意继续听"),
        "interest": _level(state.interest, good_high=True, low="兴趣不足", mid="正常兴趣", high="强兴趣/适合深挖"),
        "pressure": _level(state.pressure, good_high=False, low="低压引导", mid="正常压力", high="高压追问"),
        "skepticism": _level(state.skepticism, good_high=False, low="基本信任", mid="保留怀疑", high="强怀疑/要求证据"),
        "strictness": _level(state.strictness, good_high=False, low="宽松", mid="正常严格", high="高标准/硬指标"),
        "depth_preference": _level(state.depth_preference, good_high=True, low="浅层推进", mid="适度深挖", high="强技术/科研深挖"),
    }


def _level(value: int, good_high: bool, low: str, mid: str, high: str) -> str:
    if value >= 70:
        return high
    if value >= 45:
        return mid
    return low


def _target_question_type(
    state: InterviewState,
    scenario: str,
    mode: str,
    reward_ids: list[str],
    recent_types: list[str],
) -> tuple[str, str]:
    if state.question_count == 0:
        return "opening", "第一问先建立候选人主线"
    if "vague_warning" in reward_ids:
        return "evidence_challenge", "上一轮回答空泛，下一问必须追证据和个人贡献"
    if "evidence_crit" in reward_ids:
        return "validation_deep_dive", "上一轮证据较强，下一问验证可复现性和可信度"
    if "logic_combo" in reward_ids and _count_recent_reward(reward_ids, "logic_combo") >= 1:
        return "scenario", "逻辑表现较好，升级到迁移和反事实问题"
    if "pressure_break" in reward_ids:
        return "reflection", "抗压成功后，转向复盘和稳定性验证"
    if state.skepticism >= 66:
        return "pressure", "怀疑值较高，优先验证真实性和含金量"
    if state.strictness >= 70:
        return "technical" if scenario != "academic" else "research", "严格值较高，要求方法、指标和边界"
    if mode == "pressure" or state.pressure >= 64:
        return "pressure", "压力模式或压力值较高，保持直接追问"
    if mode == "deep_dive" or state.depth_preference >= 78:
        return "research" if scenario == "academic" else "technical", "深挖偏好较高，进入纵深细节"
    if mode == "friendly" and state.mood >= 65:
        return "experience" if "experience" not in recent_types[-2:] else "motivation", "友好模式先帮助候选人展开主线"
    if state.interest >= 78:
        return "technical" if scenario == "job" else "research", "兴趣值较高，深挖当前亮点"
    return "experience", "默认推进核心经历"


def _alternate_type(current: str, scenario: str, mode: str, recent_types: list[str]) -> str:
    pool = ["experience", "technical", "pressure", "reflection", "motivation"]
    if scenario == "academic":
        pool = ["experience", "research", "pressure", "reflection", "motivation"]
    if mode == "pressure":
        pool = ["pressure", "evidence_challenge", "technical", "reflection"]
    if mode == "deep_dive":
        pool = ["technical" if scenario != "academic" else "research", "validation_deep_dive", "scenario", "reflection"]
    for item in pool:
        if item != current and item not in recent_types[-2:]:
            return item
    return pool[0]


def _tone(state: InterviewState, mode: str, persona: str) -> str:
    parts = []
    if persona == "cold_mentor":
        parts.append("冷静、简短、学术审稿式")
    elif persona == "pressure_hr":
        parts.append("直接、带压迫感、关注动机和稳定性")
    elif persona == "friendly_senior":
        parts.append("自然、鼓励、但会追问细节")
    else:
        parts.append("专业、克制、技术负责人风格")

    if state.pressure >= 65 or mode == "pressure":
        parts.append("问题更短更尖锐")
    if state.mood <= 40:
        parts.append("先指出上一轮不清楚之处")
    if state.interest >= 80:
        parts.append("表现出兴趣并继续深挖")
    return "；".join(parts)


def _must_ask(target_type: str, scenario: str, state: InterviewState, reward_ids: list[str]) -> list[str]:
    mapping = {
        "opening": ["个人主线", "目标方向", "最希望被追问的经历"],
        "experience": ["个人贡献", "关键动作", "可验证结果"],
        "technical": ["方法选择", "实现细节", "指标或性能", "失败边界"],
        "research": ["研究问题", "方法假设", "实验设计", "评价指标"],
        "motivation": ["选择原因", "匹配度", "长期规划"],
        "pressure": ["证据", "个人贡献边界", "不足或失败", "复盘"],
        "scenario": ["条件变化", "迁移方案", "优先级取舍"],
        "reflection": ["做得不好的地方", "后来如何修正", "下次怎么做"],
        "evidence_challenge": ["数字或样例", "谁做了什么", "如何证明不是包装"],
        "validation_deep_dive": ["baseline", "对比实验", "可复现性", "局限性"],
    }
    items = list(mapping.get(target_type, ["个人贡献", "证据", "结果"]))
    if scenario == "academic" and "导师/课题匹配" not in items and target_type in {"motivation", "research"}:
        items.append("导师/课题匹配")
    if state.strictness >= 70 and "量化指标" not in items:
        items.append("量化指标")
    if "vague_warning" in reward_ids and "不要接受泛泛描述" not in items:
        items.append("不要接受泛泛描述")
    return items


def _preferred_answer(target_type: str, scenario: str, mode: str) -> str:
    if target_type in {"technical", "research", "validation_deep_dive"}:
        return "先给结论，再说明方法、实验/实现、指标、局限和个人贡献。"
    if target_type in {"pressure", "evidence_challenge"}:
        return "直接回应质疑，用事实、数字、边界和复盘支撑，不绕开问题。"
    if target_type == "scenario":
        return "说明假设变化后的判断依据、取舍顺序和备选方案。"
    if scenario == "academic":
        return "把经历上升到问题意识、方法选择和未来研究计划。"
    if mode == "friendly":
        return "自然讲清背景、行动、结果和成长，不需要过度防御。"
    return "结构化说明背景、行动、结果、证据和反思。"


def _avoid(recent_types: list[str], reward_ids: list[str]) -> list[str]:
    avoid = ["重复上一题", "泛泛要求介绍项目", "一次问多个互不相关的大问题"]
    if recent_types:
        avoid.append(f"连续追问 {recent_types[-1]} 类型")
    if "evidence_crit" in reward_ids:
        avoid.append("继续停留在表层经历介绍")
    return avoid


def _difficulty_guidance(state: InterviewState, reward_ids: list[str]) -> str:
    if "vague_warning" in reward_ids:
        return "难度不一定升高，但必须更具体、更封闭，逼出证据。"
    if state.interest >= 82 and state.mood >= 60:
        return "可提升半档难度，问迁移、反事实或边界。"
    if state.pressure >= 68 or state.skepticism >= 68:
        return "保持压力，但问题要单点清晰。"
    return "维持当前难度，确保题型轮换。"


def _recent_question_types(session: dict[str, Any]) -> list[str]:
    types = []
    for item in session.get("history") or []:
        question = item.get("question")
        if isinstance(question, dict) and question.get("question_type"):
            types.append(str(question["question_type"]))
    return types


def _recent_rewards(session: dict[str, Any]) -> list[dict[str, Any]]:
    rewards = []
    for item in session.get("history") or []:
        for reward in item.get("rewards") or []:
            if isinstance(reward, dict):
                rewards.append(
                    {
                        "id": reward.get("id"),
                        "title": reward.get("title"),
                        "kind": reward.get("kind"),
                        "state_delta": reward.get("state_delta") or {},
                    }
                )
    return rewards


def _count_recent_reward(reward_ids: list[str], event_id: str) -> int:
    return Counter(reward_ids[-5:]).get(event_id, 0)
