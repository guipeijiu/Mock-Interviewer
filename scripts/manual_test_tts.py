import json
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.tts_service import TTSClient


def main() -> None:
    settings = load_settings()
    output = settings.audio_dir / "manual_tts_test.mp3"
    result = TTSClient(settings).synthesize("你好，我是今天的模拟面试官。请先做一个简短的自我介绍。", output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"音频文件: {Path(result['audio_path']).resolve() if result.get('audio_path') else '未生成'}")


if __name__ == "__main__":
    main()
