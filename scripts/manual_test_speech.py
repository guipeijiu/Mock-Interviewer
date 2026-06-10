import json
import os
import sys
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.speech_service import SpeechClient


def main() -> None:
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    if len(sys.argv) < 2:
        raise SystemExit("用法: python scripts/manual_test_speech.py <音频路径.wav|mp3|webm|m4a>")
    preview_only = "--full" not in sys.argv
    result = SpeechClient(load_settings()).transcribe(Path(sys.argv[1]))
    if preview_only and result.get("text"):
        text = result["text"]
        compact = dict(result)
        compact["text_length"] = len(text)
        compact["text_preview"] = text[:500]
        compact.pop("text", None)
        print(json.dumps(compact, ensure_ascii=False, indent=2))
        return
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
