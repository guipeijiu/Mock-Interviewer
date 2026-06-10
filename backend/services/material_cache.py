from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.config import Settings


class MaterialCache:
    def __init__(self, settings: Settings) -> None:
        self.cache_dir = settings.upload_dir.parent / "materials"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def save(self, material_id: str, payload: dict[str, Any]) -> None:
        path = self._path(material_id)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8-sig")

    def load(self, material_id: str) -> dict[str, Any]:
        path = self._path(material_id)
        if not path.exists():
            raise FileNotFoundError(material_id)
        return json.loads(path.read_text(encoding="utf-8-sig"))

    def delete(self, material_id: str) -> bool:
        path = self._path(material_id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def clear(self) -> int:
        count = 0
        for path in self.cache_dir.glob("*.json"):
            path.unlink()
            count += 1
        return count

    def list(self) -> list[dict[str, Any]]:
        items = []
        for path in sorted(self.cache_dir.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True):
            try:
                payload = json.loads(path.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            parse_result = payload.get("parse_result") or {}
            profile = payload.get("profile") or {}
            items.append(
                {
                    "material_id": payload.get("material_id") or path.stem,
                    "file_name": parse_result.get("file_name") or path.stem,
                    "scenario": profile.get("scenario") or payload.get("scenario") or "unknown",
                    "target": (profile.get("target") or {}).get("title") or "",
                    "updated_at": path.stat().st_mtime,
                }
            )
        return items

    def _path(self, material_id: str) -> Path:
        safe_id = "".join(ch for ch in material_id if ch.isalnum() or ch in "-_")
        return self.cache_dir / f"{safe_id}.json"
