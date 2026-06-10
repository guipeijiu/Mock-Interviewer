import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.llm_client import LLMClient


def main() -> None:
    settings = load_settings()
    client = LLMClient(settings)
    result = client.chat(
        [
            {"role": "system", "content": "你是一个简洁的测试助手。"},
            {"role": "user", "content": "请只回答：DeepSeek key 测试成功"},
        ],
        temperature=0,
    )
    print(result["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
