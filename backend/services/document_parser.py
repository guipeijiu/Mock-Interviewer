from __future__ import annotations

from pathlib import Path

from backend.models.material import FileType, MaterialParseResult, ParseMethod
from backend.services.file_detector import detect_file_type


def parse_document(file_path: str | Path, file_id: str = "") -> MaterialParseResult:
    path = Path(file_path)
    file_type = detect_file_type(path)

    if file_type == FileType.PDF:
        return _parse_pdf(path, file_id)
    if file_type == FileType.DOCX:
        return _parse_docx(path, file_id)
    if file_type == FileType.TXT:
        return _parse_txt(path, file_id)
    if file_type == FileType.IMAGE:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=file_type,
            parse_method=ParseMethod.OCR,
            warnings=["图片文件需要 OCR 或视觉模型处理，当前文档解析模块不直接解析图片。"],
        )

    return MaterialParseResult(
        file_id=file_id,
        file_name=path.name,
        file_type=FileType.UNKNOWN,
        parse_method=ParseMethod.UNSUPPORTED,
        warnings=[f"不支持的文件类型: {path.suffix or '无扩展名'}"],
    )


def _parse_txt(path: Path, file_id: str) -> MaterialParseResult:
    try:
        raw_text = path.read_text(encoding="utf-8-sig").strip()
    except UnicodeDecodeError:
        raw_text = path.read_text(encoding="gbk", errors="replace").strip()
    except Exception as exc:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=FileType.TXT,
            parse_method=ParseMethod.TEXT_EXTRACT,
            warnings=[f"文本解析失败: {exc}"],
        )

    warnings = []
    if not raw_text:
        warnings.append("文本文件为空。")

    return MaterialParseResult(
        file_id=file_id,
        file_name=path.name,
        file_type=FileType.TXT,
        parse_method=ParseMethod.TEXT_EXTRACT,
        raw_text=raw_text,
        confidence=1.0 if raw_text else 0.0,
        warnings=warnings,
    )


def _parse_pdf(path: Path, file_id: str) -> MaterialParseResult:
    warnings: list[str] = []
    try:
        from pypdf import PdfReader
    except ImportError:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=FileType.PDF,
            parse_method=ParseMethod.TEXT_EXTRACT,
            warnings=["缺少依赖 pypdf，请先安装 requirements.txt。"],
        )

    try:
        reader = PdfReader(str(path))
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if not text.strip():
                warnings.append(f"第 {index} 页未提取到文本，可能需要 OCR。")
            pages.append(text)
        raw_text = "\n\n".join(pages).strip()
    except Exception as exc:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=FileType.PDF,
            parse_method=ParseMethod.TEXT_EXTRACT,
            warnings=[f"PDF 解析失败: {exc}"],
        )

    if not raw_text:
        warnings.append("PDF 未提取到有效文本，建议走 OCR 或视觉识别。")

    return MaterialParseResult(
        file_id=file_id,
        file_name=path.name,
        file_type=FileType.PDF,
        parse_method=ParseMethod.TEXT_EXTRACT,
        raw_text=raw_text,
        confidence=0.85 if raw_text else 0.0,
        warnings=warnings,
    )


def _parse_docx(path: Path, file_id: str) -> MaterialParseResult:
    try:
        from docx import Document
    except ImportError:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=FileType.DOCX,
            parse_method=ParseMethod.TEXT_EXTRACT,
            warnings=["缺少依赖 python-docx，请先安装 requirements.txt。"],
        )

    try:
        document = Document(str(path))
        parts: list[str] = []
        parts.extend(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())

        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        raw_text = "\n".join(parts).strip()
    except Exception as exc:
        return MaterialParseResult(
            file_id=file_id,
            file_name=path.name,
            file_type=FileType.DOCX,
            parse_method=ParseMethod.TEXT_EXTRACT,
            warnings=[f"Word 解析失败: {exc}"],
        )

    warnings = []
    if not raw_text:
        warnings.append("Word 文档未提取到有效文本，可能是图片型简历。")

    return MaterialParseResult(
        file_id=file_id,
        file_name=path.name,
        file_type=FileType.DOCX,
        parse_method=ParseMethod.TEXT_EXTRACT,
        raw_text=raw_text,
        confidence=0.9 if raw_text else 0.0,
        warnings=warnings,
    )
