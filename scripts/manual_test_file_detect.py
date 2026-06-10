import sys
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.services.file_detector import detect_file_type


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("用法: python scripts/manual_test_file_detect.py <文件路径>")
    path = Path(sys.argv[1])
    print(detect_file_type(path))


if __name__ == "__main__":
    main()
