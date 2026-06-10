from __future__ import annotations

from pathlib import Path

from backend.config import Settings


class OCRClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def image_to_text(self, image_path: str | Path) -> dict:
        provider = self.settings.ocr_provider.lower()
        if provider == "disabled":
            return {
                "text": "",
                "confidence": None,
                "provider": "disabled",
                "warnings": ["OCR_PROVIDER=disabled，图片识别尚未启用。"],
            }
        if provider == "tesseract":
            return self._tesseract(image_path)
        if provider == "paddleocr":
            return self._paddleocr(image_path)
        return {
            "text": "",
            "confidence": None,
            "provider": provider,
            "warnings": [f"未知 OCR_PROVIDER: {provider}"],
        }

    def _tesseract(self, image_path: str | Path) -> dict:
        try:
            import pytesseract
            from PIL import Image
        except ImportError:
            return {
                "text": "",
                "confidence": None,
                "provider": "tesseract",
                "warnings": ["缺少 pytesseract 或 Pillow，且本机需安装 Tesseract 程序和语言包。"],
            }

        text = pytesseract.image_to_string(Image.open(image_path), lang=self.settings.ocr_language)
        return {
            "text": text.strip(),
            "confidence": None,
            "provider": "tesseract",
            "warnings": [],
        }

    def _paddleocr(self, image_path: str | Path) -> dict:
        try:
            from paddleocr import PaddleOCR
        except ImportError:
            return {
                "text": "",
                "confidence": None,
                "provider": "paddleocr",
                "warnings": ["缺少 paddleocr。安装后首次运行可能需要下载 OCR 模型。"],
            }

        ocr = PaddleOCR(use_angle_cls=True, lang="ch")
        result = ocr.ocr(str(image_path), cls=True)
        lines: list[str] = []
        scores: list[float] = []
        for page in result or []:
            for item in page or []:
                if len(item) >= 2:
                    text, score = item[1]
                    lines.append(text)
                    scores.append(float(score))
        confidence = sum(scores) / len(scores) if scores else None
        return {
            "text": "\n".join(lines).strip(),
            "confidence": confidence,
            "provider": "paddleocr",
            "warnings": [],
        }
