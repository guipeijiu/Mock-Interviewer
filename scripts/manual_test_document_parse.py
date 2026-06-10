import sys
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.services.document_parser import parse_document


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("用法: python scripts/manual_test_document_parse.py <PDF或Word路径>")
    result = parse_document(Path(sys.argv[1]))
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
