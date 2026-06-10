from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.config import Settings


class SessionStore:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.settings.record_dir.mkdir(parents=True, exist_ok=True)

    def save(self, session: dict[str, Any]) -> None:
        path = self._path(session["session_id"])
        path.write_text(json.dumps(session, ensure_ascii=False, indent=2), encoding="utf-8-sig")

    def load(self, session_id: str) -> dict[str, Any]:
        path = self._path(session_id)
        if not path.exists():
            raise FileNotFoundError(session_id)
        return json.loads(path.read_text(encoding="utf-8-sig"))

    def list_records(self) -> list[dict[str, Any]]:
        records = []
        for path in sorted(self.settings.record_dir.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True):
            try:
                session = json.loads(path.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            history = session.get("history") or []
            records.append(
                {
                    "session_id": session.get("session_id") or path.stem,
                    "scenario": session.get("scenario") or "unknown",
                    "target_hint": session.get("target_hint") or "",
                    "question_count": (session.get("state") or {}).get("question_count", len(history)),
                    "finished": bool(session.get("finished")),
                    "updated_at": path.stat().st_mtime,
                    "file_name": path.name,
                }
            )
        return records

    def delete(self, session_id: str) -> bool:
        path = self._path(session_id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def clear(self) -> int:
        count = 0
        for path in self.settings.record_dir.glob("*.json"):
            path.unlink()
            count += 1
        return count

    def _path(self, session_id: str) -> Path:
        safe_id = "".join(ch for ch in session_id if ch.isalnum() or ch in "-_")
        return self.settings.record_dir / f"{safe_id}.json"
