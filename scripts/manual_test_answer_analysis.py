import json

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.answer_service import AnswerService


def main() -> None:
    session = {
        "session_id": "manual",
        "scenario": "job",
        "state": {},
        "history": [],
    }
    answer = (
        "我主要负责数据清洗、BERT 微调和错误样本分析。"
        "数据集大约有 5000 条样本，使用 F1-score 作为主要指标，"
        "并和 TF-IDF 加 SVM 的 baseline 做了对比。"
    )
    analysis = AnswerService(load_settings()).analyze(session, answer)
    print(json.dumps(analysis, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
