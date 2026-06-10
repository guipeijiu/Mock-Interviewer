import sys
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.ocr_service import OCRClient


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("用法: python scripts/manual_test_ocr.py <图片路径>")
    client = OCRClient(load_settings())
    print(client.image_to_text(Path(sys.argv[1])))


if __name__ == "__main__":
    main()
