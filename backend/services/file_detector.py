from __future__ import annotations

from pathlib import Path

from backend.models.material import FileType


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def detect_file_type(file_path: str | Path) -> FileType:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return FileType.PDF
    if suffix == ".docx":
        return FileType.DOCX
    if suffix == ".txt":
        return FileType.TXT
    if suffix in IMAGE_EXTENSIONS:
        return FileType.IMAGE
    return FileType.UNKNOWN
