import json

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.report_service import ReportService


def main() -> None:
    session = {
        "session_id": "manual",
        "scenario": "job",
        "state": {"question_count": 1},
        "history": [
            {
                "question": {"question": "请介绍一个项目。"},
                "answer": "我负责 BERT 微调，使用 5000 条数据并用 F1-score 评估。",
                "analysis": {
                    "clarity": 7,
                    "depth": 7,
                    "relevance": 8,
                    "evidence": 7,
                    "problems": [],
                },
            }
        ],
    }
    report = ReportService(load_settings()).generate(session)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
