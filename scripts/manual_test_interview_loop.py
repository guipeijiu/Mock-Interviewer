import json
from uuid import uuid4

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.models.interview import InterviewState
from backend.services.answer_service import AnswerService
from backend.services.interview_engine import create_initial_state
from backend.services.profile_service import ProfileService
from backend.services.question_service import QuestionService
from backend.services.report_service import ReportService
from backend.services.state_manager import apply_state_delta, can_finish


DEV_ANSWERS = [
    "我目前关注自然语言处理方向，做过文本分类和信息抽取项目，希望展示我的建模、实验和工程能力。",
    "在 BERT 文本分类项目里，我负责数据清洗、模型微调和错误样本分析，使用 F1-score 评价效果。",
    "我当时遇到的困难是类别样本不均衡，尝试了重新划分数据、调整 loss 权重和分析混淆类别。",
    "如果从科研角度看，这个问题可以定义为低资源场景下的中文文本分类鲁棒性问题。",
    "信息抽取项目里，我参与标注规范设计，也对技能实体和学历要求做了规则与模型对比。",
    "我的个人贡献主要是实验设计和结果分析，团队其他成员负责部分数据标注和接口联调。",
    "如果重新做，我会补充消融实验，并记录不同预训练模型、学习率和最大长度对结果的影响。",
    "我希望面试官关注我把算法实验落到实际系统中的能力，也希望继续提升研究问题抽象能力。",
]


def main() -> None:
    settings = load_settings()
    text = open("samples/sample_material.txt", encoding="utf-8-sig").read()
    profile = ProfileService(settings).extract(text, scenario="job")
    state = create_initial_state(settings, focus=profile.get("interview_focus") or [])
    session = {
        "session_id": uuid4().hex,
        "scenario": "job",
        "target_hint": "研究生申请",
        "profile": profile,
        "state": state.model_dump(),
        "history": [],
        "finished": False,
    }

    for answer in DEV_ANSWERS:
        question = QuestionService(settings).generate(session)
        state = InterviewState(**session["state"])
        state.question_count += 1
        state = apply_state_delta(state, question.get("state_delta") or {})
        session["state"] = state.model_dump()

        analysis = AnswerService(settings).analyze(session, answer)
        state = apply_state_delta(InterviewState(**session["state"]), analysis.get("state_delta") or {})
        session["state"] = state.model_dump()
        session["history"].append({"question": question, "answer": answer, "analysis": analysis})

        if can_finish(InterviewState(**session["state"])):
            break

    report = ReportService(settings).generate(session)
    print(json.dumps({"session": session, "report": report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
