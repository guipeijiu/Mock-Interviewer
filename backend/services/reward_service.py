from __future__ import annotations

from typing import Any

from backend.models.interview import InterviewState


def apply_rewards(session: dict[str, Any], analysis: dict[str, Any], state: InterviewState) -> tuple[list[dict[str, Any]], dict[str, int]]:
    mechanics = session.setdefault("mechanics", {"combo": 0, "last_avg": None, "events": []})
    rewards: list[dict[str, Any]] = []

    avg = _avg_score(analysis)
    previous_avg = mechanics.get("last_avg")
    mode = session.get("mode") or state.mode or "mixed"
    scenario = session.get("scenario") or "unknown"
    problems = analysis.get("problems") or []
    good_points = analysis.get("good_points") or []

    if analysis.get("evidence", 0) >= 7:
        rewards.append(
            _event(
                "evidence_crit",
                "证据暴击",
                "good",
                "指标、实验或个人贡献落地了，面试官没法只靠怀疑压你。",
                {"interest": 4, "skepticism": -5, "pressure": -2},
            )
        )

    if analysis.get("clarity", 0) >= 7 and analysis.get("depth", 0) >= 7 and analysis.get("relevance", 0) >= 7:
        mechanics["combo"] = int(mechanics.get("combo") or 0) + 1
        rewards.append(
            _event(
                "logic_combo",
                f"逻辑连击 x{mechanics['combo']}",
                "good",
                "结构、深度、相关性同时在线，面试官开始认真听。",
                {"mood": 3, "interest": 4, "skepticism": -3},
            )
        )
    else:
        mechanics["combo"] = 0

    if state.pressure >= 58 and avg >= 6:
        rewards.append(
            _event(
                "pressure_break",
                "抗压成功",
                "good",
                "压力没把回答打散，这轮算你稳住了。",
                {"mood": 4, "pressure": -5, "interest": 2},
            )
        )

    if previous_avg is not None and previous_avg < 5 and avg >= 6:
        rewards.append(
            _event(
                "recovery",
                "补救加分",
                "good",
                "上一轮有坑，这一轮补回来了，真实面试里这很值钱。",
                {"mood": 5, "interest": 3, "skepticism": -4},
            )
        )

    if scenario == "academic" and analysis.get("depth", 0) >= 7 and analysis.get("evidence", 0) >= 6:
        rewards.append(
            _event(
                "research_flavor",
                "科研味上来了",
                "good",
                "问题意识、方法或实验依据开始成形。",
                {"interest": 5, "strictness": -2},
            )
        )

    if mode == "deep_dive" and analysis.get("depth", 0) >= 7:
        rewards.append(
            _event(
                "deep_dive_bonus",
                "深挖有效",
                "good",
                "你没有只停在标题党，技术细节开始能追。",
                {"interest": 3, "depth_preference": 2},
            )
        )

    if _is_vague(analysis, avg):
        rewards.append(
            _event(
                "vague_warning",
                "空泛警告",
                "bad",
                "关键词有了，但证据、边界或结果还没落地。",
                {"pressure": 4, "skepticism": 4, "strictness": 2, "mood": -2},
            )
        )

    if mode == "friendly" and avg >= 5 and good_points:
        rewards.append(
            _event(
                "encouragement",
                "表达热身成功",
                "good",
                "友好模式下，能讲清主线就先给你攒手感。",
                {"mood": 3, "interest": 2, "pressure": -2},
            )
        )

    if not rewards and avg >= 6:
        rewards.append(
            _event(
                "steady",
                "稳定发挥",
                "neutral",
                "没有爆点，但也没有明显翻车，继续推进。",
                {"mood": 2, "interest": 1},
            )
        )

    mechanics["last_avg"] = avg
    mechanics["events"] = (mechanics.get("events") or [])[-20:] + rewards
    return rewards, _merge_deltas(rewards)


def _avg_score(analysis: dict[str, Any]) -> float:
    keys = ("clarity", "depth", "relevance", "evidence", "confidence")
    values = []
    for key in keys:
        try:
            values.append(float(analysis.get(key) or 0))
        except (TypeError, ValueError):
            values.append(0.0)
    return sum(values) / len(values)


def _is_vague(analysis: dict[str, Any], avg: float) -> bool:
    if avg < 4.8:
        return True
    if analysis.get("evidence", 0) <= 4 and (analysis.get("problems") or []):
        return True
    return False


def _event(event_id: str, title: str, kind: str, detail: str, delta: dict[str, int]) -> dict[str, Any]:
    return {"id": event_id, "title": title, "kind": kind, "detail": detail, "state_delta": delta}


def _merge_deltas(rewards: list[dict[str, Any]]) -> dict[str, int]:
    merged: dict[str, int] = {}
    for reward in rewards:
        for key, value in (reward.get("state_delta") or {}).items():
            try:
                merged[key] = merged.get(key, 0) + int(value)
            except (TypeError, ValueError):
                continue
    return merged
