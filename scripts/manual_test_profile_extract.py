import json
import sys
from pathlib import Path

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.services.profile_service import ProfileService


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("samples/sample_material.txt")
    scenario = sys.argv[2] if len(sys.argv) > 2 else "job"
    text = path.read_text(encoding="utf-8-sig")
    profile = ProfileService(load_settings()).extract(text, scenario=scenario)
    print(json.dumps(profile, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
