import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.llm_client import LLMClient


def main() -> None:
    settings = load_settings()
    if not settings.minimax_api_key:
        raise SystemExit("MINIMAX_API_KEY 未配置。")

    object.__setattr__(settings, "llm_provider", "minimax")
    client = LLMClient(settings)
    result = client.chat(
        [
            {"role": "system", "content": "你是一个简洁的测试助手。"},
            {"role": "user", "content": "请只回答：MiniMax key 测试成功"},
        ],
        temperature=0,
    )
    print(result["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
