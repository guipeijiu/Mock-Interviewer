from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ[key] = value


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _default_speech_initial_prompt() -> str:
    return (
        "以下是普通话模拟面试回答，输出简体中文。可能包含强化学习、深度学习、"
        "多智能体、仿真环境、数理基础、实践训练、机器人、路径规划、NLP、"
        "BERT、Transformer、PyTorch、FastAPI、F1-score 等技术词。"
    )


@dataclass(frozen=True)
class Settings:
    app_env: str
    llm_provider: str
    deepseek_api_key: str
    deepseek_base_url: str
    deepseek_model: str
    minimax_api_key: str
    minimax_base_url: str
    minimax_text_model: str
    minimax_tts_model: str
    minimax_voice_id: str
    tts_provider: str
    vision_provider: str
    ocr_provider: str
    ocr_language: str
    speech_provider: str
    speech_model: str
    speech_model_dir: Path
    speech_language: str
    speech_device: str
    speech_compute_type: str
    speech_to_simplified: bool
    speech_vad_filter: bool
    speech_beam_size: int
    speech_condition_on_previous_text: bool
    speech_initial_prompt: str
    speech_corrections: str
    speech_llm_correction: bool
    speech_api_key: str
    speech_base_url: str
    hf_endpoint: str
    hf_hub_download_timeout: str
    hf_hub_etag_timeout: str
    upload_dir: Path
    session_dir: Path
    audio_dir: Path
    record_dir: Path
    max_upload_mb: int
    min_interview_questions: int
    max_interview_questions: int


def load_settings() -> Settings:
    _load_dotenv(ROOT_DIR / ".env")

    upload_dir = ROOT_DIR / os.getenv("UPLOAD_DIR", "storage/uploads")
    session_dir = ROOT_DIR / os.getenv("SESSION_DIR", "storage/sessions")
    audio_dir = ROOT_DIR / os.getenv("AUDIO_DIR", "storage/audio")
    record_dir = ROOT_DIR / os.getenv("RECORD_DIR", "storage/records")
    speech_model_dir = ROOT_DIR / os.getenv("SPEECH_MODEL_DIR", "storage/models/whisper")

    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        llm_provider=os.getenv("LLM_PROVIDER", "deepseek"),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", ""),
        deepseek_base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        minimax_api_key=os.getenv("MINIMAX_API_KEY", ""),
        minimax_base_url=os.getenv("MINIMAX_BASE_URL", "https://api.minimax.io/v1"),
        minimax_text_model=os.getenv("MINIMAX_TEXT_MODEL", "MiniMax-M2.7"),
        minimax_tts_model=os.getenv("MINIMAX_TTS_MODEL", "speech-2.8-turbo"),
        minimax_voice_id=os.getenv("MINIMAX_VOICE_ID", ""),
        tts_provider=os.getenv("TTS_PROVIDER", "disabled"),
        vision_provider=os.getenv("VISION_PROVIDER", "disabled"),
        ocr_provider=os.getenv("OCR_PROVIDER", "disabled"),
        ocr_language=os.getenv("OCR_LANGUAGE", "chi_sim+eng"),
        speech_provider=os.getenv("SPEECH_PROVIDER", "disabled"),
        speech_model=os.getenv("SPEECH_MODEL", "base"),
        speech_model_dir=speech_model_dir,
        speech_language=os.getenv("SPEECH_LANGUAGE", "zh"),
        speech_device=os.getenv("SPEECH_DEVICE", "cpu"),
        speech_compute_type=os.getenv("SPEECH_COMPUTE_TYPE", "int8"),
        speech_to_simplified=os.getenv("SPEECH_TO_SIMPLIFIED", "true").lower() in {"1", "true", "yes", "on"},
        speech_vad_filter=os.getenv("SPEECH_VAD_FILTER", "true").lower() in {"1", "true", "yes", "on"},
        speech_beam_size=_get_int("SPEECH_BEAM_SIZE", 5),
        speech_condition_on_previous_text=os.getenv("SPEECH_CONDITION_ON_PREVIOUS_TEXT", "false").lower()
        in {"1", "true", "yes", "on"},
        speech_initial_prompt=os.getenv("SPEECH_INITIAL_PROMPT", _default_speech_initial_prompt()),
        speech_corrections=os.getenv("SPEECH_CORRECTIONS", ""),
        speech_llm_correction=os.getenv("SPEECH_LLM_CORRECTION", "true").lower() in {"1", "true", "yes", "on"},
        speech_api_key=os.getenv("SPEECH_API_KEY", ""),
        speech_base_url=os.getenv("SPEECH_BASE_URL", ""),
        hf_endpoint=os.getenv("HF_ENDPOINT", "https://hf-mirror.com"),
        hf_hub_download_timeout=os.getenv("HF_HUB_DOWNLOAD_TIMEOUT", "120"),
        hf_hub_etag_timeout=os.getenv("HF_HUB_ETAG_TIMEOUT", "120"),
        upload_dir=upload_dir,
        session_dir=session_dir,
        audio_dir=audio_dir,
        record_dir=record_dir,
        max_upload_mb=_get_int("MAX_UPLOAD_MB", 20),
        min_interview_questions=_get_int("MIN_INTERVIEW_QUESTIONS", 8),
        max_interview_questions=_get_int("MAX_INTERVIEW_QUESTIONS", 15),
    )


def ensure_storage(settings: Settings) -> None:
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.session_dir.mkdir(parents=True, exist_ok=True)
    settings.audio_dir.mkdir(parents=True, exist_ok=True)
    settings.record_dir.mkdir(parents=True, exist_ok=True)
    settings.speech_model_dir.mkdir(parents=True, exist_ok=True)
