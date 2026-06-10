from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class FileType(StrEnum):
    PDF = "pdf"
    DOCX = "docx"
    IMAGE = "image"
    TXT = "txt"
    UNKNOWN = "unknown"


class ParseMethod(StrEnum):
    TEXT_EXTRACT = "text_extract"
    OCR = "ocr"
    VISION = "vision"
    MIXED = "mixed"
    UNSUPPORTED = "unsupported"


class MaterialParseResult(BaseModel):
    file_id: str = ""
    file_name: str
    file_type: FileType
    parse_method: ParseMethod
    raw_text: str = ""
    confidence: float | None = None
    warnings: list[str] = Field(default_factory=list)
