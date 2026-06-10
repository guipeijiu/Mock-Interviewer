import json

import _bootstrap  # noqa: F401

from fastapi.testclient import TestClient

from backend.main import app
from backend.config import load_settings
from backend.services.profile_service import ProfileService


ANSWERS = [
    "我目前关注自然语言处理方向，做过文本分类和信息抽取项目，希望展示建模、实验和工程能力。",
    "在 BERT 文本分类项目里，我负责数据清洗、模型微调和错误样本分析，使用 F1-score 评价效果。",
    "困难是类别样本不均衡，我尝试调整 loss 权重，并通过混淆矩阵定位容易错分的类别。",
    "我参与了招聘文本信息抽取的标注规范设计，并比较了规则方法和深度学习方法。",
    "我的个人贡献是实验设计和结果分析，团队成员负责部分标注和接口联调。",
    "如果重新做，我会补充消融实验，并记录不同模型和超参数对结果的影响。",
    "我希望关注我的算法实验能力，以及把模型接入 FastAPI 服务的工程能力。",
    "压力场景下，我会用数据、代码提交记录和实验报告证明自己的贡献。",
]


def main() -> None:
    settings = load_settings()
    text = open("samples/sample_material.txt", encoding="utf-8-sig").read()
    profile = ProfileService(settings).extract(text, scenario="job")
    client = TestClient(app)

    start = client.post(
        "/api/interview/start",
        json={"profile": profile, "scenario": "job", "target_hint": "NLP 算法实习生"},
    )
    start.raise_for_status()
    data = start.json()
    session_id = data["session_id"]

    last = data
    for answer in ANSWERS:
        response = client.post(f"/api/interview/{session_id}/answer", json={"answer_text": answer})
        response.raise_for_status()
        last = response.json()
        if last["can_finish"]:
            break

    finish = client.post(f"/api/interview/{session_id}/finish")
    finish.raise_for_status()
    print(json.dumps({"start": data, "last": last, "finish": finish.json()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
