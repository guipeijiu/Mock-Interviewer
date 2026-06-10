from __future__ import annotations

import os
from pathlib import Path
import re

from backend.config import Settings


os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")


DEFAULT_SPEECH_CORRECTIONS = {
    "访真": "仿真",
    "访就": "仿真",
    "访真环境": "仿真环境",
    "访就环境": "仿真环境",
    "访真软件": "仿真软件",
    "顺利秘密": "数理基础",
    "顺利密密": "数理基础",
    "数理秘密": "数理基础",
    "交广": "较广",
    "打擦": "打下",
    "仿就": "仿真",
    "底层的数学代码": "底层的数学原理和代码",
    "时间训练": "实践训练",
    "强华学习": "强化学习",
    "强化训练": "强化学习",
    "东瓦太": "多智能体",
    "多智媒体": "多智能体",
    "多智能题": "多智能体",
}


class SpeechClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def transcribe(self, audio_path: str | Path, language: str | None = None) -> dict:
        language = language or self.settings.speech_language
        provider = self.settings.speech_provider.lower()
        if provider == "disabled":
            return {
                "text": "",
                "raw_text": "",
                "language": language,
                "duration": 0,
                "confidence": None,
                "provider": "disabled",
                "warnings": ["SPEECH_PROVIDER=disabled, speech recognition is not enabled."],
            }
        if provider == "local_whisper":
            return self._local_whisper(audio_path, language)
        return {
            "text": "",
            "raw_text": "",
            "language": language,
            "duration": 0,
            "confidence": None,
            "provider": provider,
            "warnings": [f"Speech provider {provider} is not implemented yet."],
        }

    def _local_whisper(self, audio_path: str | Path, language: str) -> dict:
        os.environ["HF_HUB_DISABLE_XET"] = "1"
        if self.settings.hf_endpoint:
            os.environ["HF_ENDPOINT"] = self.settings.hf_endpoint
        os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = self.settings.hf_hub_download_timeout
        os.environ["HF_HUB_ETAG_TIMEOUT"] = self.settings.hf_hub_etag_timeout

        try:
            from faster_whisper import WhisperModel
        except ImportError:
            return self._openai_whisper_fallback(audio_path, language)

        model = WhisperModel(
            self.settings.speech_model,
            device=self.settings.speech_device,
            compute_type=self.settings.speech_compute_type,
            download_root=str(self.settings.speech_model_dir),
        )
        result = self._transcribe_with_faster_whisper(
            model,
            audio_path,
            language=language,
            vad_filter=self.settings.speech_vad_filter,
            warnings=[],
        )
        if not result["text"] and self.settings.speech_vad_filter:
            result = self._transcribe_with_faster_whisper(
                model,
                audio_path,
                language=language,
                vad_filter=False,
                warnings=["VAD removed all speech; retried with vad_filter=False."],
            )
        if not result["text"]:
            size = result.get("audio_size") or 0
            if size < 120_000:
                result["warnings"].append(
                    "Audio file is very small for its duration. The browser may not have recorded microphone audio."
                )
            result["warnings"].append("No speech segments were recognized.")
        return result

    def _transcribe_with_faster_whisper(self, model, audio_path: str | Path, language: str, vad_filter: bool, warnings: list[str]) -> dict:
        segments, info = model.transcribe(
            str(audio_path),
            language=language,
            beam_size=self.settings.speech_beam_size,
            vad_filter=vad_filter,
            initial_prompt=self.settings.speech_initial_prompt,
            condition_on_previous_text=self.settings.speech_condition_on_previous_text,
        )
        segment_items = []
        text_parts = []
        for segment in segments:
            segment_text = segment.text.strip()
            if not segment_text:
                continue
            text_parts.append(segment_text)
            segment_items.append(
                {
                    "start": round(float(segment.start), 2),
                    "end": round(float(segment.end), 2),
                    "text": segment_text,
                }
            )
        raw_text = "".join(text_parts).strip()
        text, normalize_warnings = _normalize_transcript(raw_text, self.settings, language)
        audio_file = Path(audio_path)
        return {
            "text": text,
            "raw_text": raw_text,
            "language": getattr(info, "language", language),
            "duration": getattr(info, "duration", None),
            "confidence": getattr(info, "language_probability", None),
            "provider": "faster-whisper",
            "audio_path": str(audio_file),
            "audio_size": audio_file.stat().st_size if audio_file.exists() else None,
            "segments": segment_items[:80],
            "vad_filter": vad_filter,
            "warnings": warnings + normalize_warnings,
        }

    def _openai_whisper_fallback(self, audio_path: str | Path, language: str) -> dict:
        try:
            import whisper
        except ImportError:
            return {
                "text": "",
                "raw_text": "",
                "language": language,
                "duration": 0,
                "confidence": None,
                "provider": "local_whisper",
                "warnings": ["Missing faster-whisper or openai-whisper in the current environment."],
            }

        model = whisper.load_model(self.settings.speech_model)
        result = model.transcribe(
            str(audio_path),
            language=language,
            initial_prompt=self.settings.speech_initial_prompt,
            condition_on_previous_text=self.settings.speech_condition_on_previous_text,
        )
        raw_text = (result.get("text") or "").strip()
        text, warnings = _normalize_transcript(raw_text, self.settings, language)
        audio_file = Path(audio_path)
        return {
            "text": text,
            "raw_text": raw_text,
            "language": result.get("language") or language,
            "duration": None,
            "confidence": None,
            "provider": "openai-whisper",
            "audio_path": str(audio_file),
            "audio_size": audio_file.stat().st_size if audio_file.exists() else None,
            "warnings": warnings,
        }


def _normalize_transcript(raw_text: str, settings: Settings, language: str | None = None) -> tuple[str, list[str]]:
    if language and not language.lower().startswith("zh"):
        return _cleanup_spacing(raw_text), []
    text = _maybe_to_simplified(raw_text, settings.speech_to_simplified)
    text = _apply_speech_corrections(text, settings.speech_corrections)
    text = _cleanup_spacing(text)
    warnings = []
    if text != raw_text:
        warnings.append("Transcript was normalized with simplified-Chinese conversion and domain corrections.")
    return text, warnings


def _apply_speech_corrections(text: str, custom_rules: str = "") -> str:
    if not text:
        return text

    rules = dict(DEFAULT_SPEECH_CORRECTIONS)
    rules.update(_parse_custom_corrections(custom_rules))
    for wrong, right in sorted(rules.items(), key=lambda item: len(item[0]), reverse=True):
        if wrong:
            text = text.replace(wrong, right)
    return text


def _parse_custom_corrections(raw: str) -> dict[str, str]:
    rules: dict[str, str] = {}
    if not raw:
        return rules
    for item in re.split(r"[;；\n]+", raw):
        item = item.strip()
        if not item:
            continue
        if "=>" in item:
            wrong, right = item.split("=>", 1)
        elif "=" in item:
            wrong, right = item.split("=", 1)
        else:
            continue
        wrong = wrong.strip()
        right = right.strip()
        if wrong and right:
            rules[wrong] = right
    return rules


def _cleanup_spacing(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([，。！？；：、])", r"\1", text)
    text = re.sub(r"([（【])\s+", r"\1", text)
    text = re.sub(r"\s+([）】])", r"\1", text)
    return text


def _maybe_to_simplified(text: str, enabled: bool) -> str:
    if not enabled or not text:
        return text
    try:
        from opencc import OpenCC
    except ImportError:
        return _basic_traditional_to_simplified(text)
    return OpenCC("t2s").convert(text)


def _basic_traditional_to_simplified(text: str) -> str:
    table = str.maketrans(
        {
            "個": "个",
            "學": "学",
            "習": "习",
            "強": "强",
            "數": "数",
            "據": "据",
            "體": "体",
            "環": "环",
            "問": "问",
            "題": "题",
            "歷": "历",
        }
    )
    return text.translate(table)
