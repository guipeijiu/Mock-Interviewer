import _bootstrap  # noqa: F401

from backend.config import ensure_storage, load_settings


def main() -> None:
    settings = load_settings()
    ensure_storage(settings)
    print("APP_ENV:", settings.app_env)
    print("LLM_PROVIDER:", settings.llm_provider)
    print("DEEPSEEK_MODEL:", settings.deepseek_model)
    print("DEEPSEEK_API_KEY_SET:", bool(settings.deepseek_api_key))
    print("MINIMAX_TEXT_MODEL:", settings.minimax_text_model)
    print("MINIMAX_API_KEY_SET:", bool(settings.minimax_api_key))
    print("TTS_PROVIDER:", settings.tts_provider)
    print("MINIMAX_TTS_MODEL:", settings.minimax_tts_model)
    print("OCR_PROVIDER:", settings.ocr_provider)
    print("SPEECH_PROVIDER:", settings.speech_provider)
    print("SPEECH_MODEL:", settings.speech_model)
    print("SPEECH_MODEL_DIR:", settings.speech_model_dir)
    print("SPEECH_DEVICE:", settings.speech_device)
    print("SPEECH_COMPUTE_TYPE:", settings.speech_compute_type)
    print("SPEECH_TO_SIMPLIFIED:", settings.speech_to_simplified)
    print("SPEECH_VAD_FILTER:", settings.speech_vad_filter)
    print("SPEECH_BEAM_SIZE:", settings.speech_beam_size)
    print("SPEECH_CONDITION_ON_PREVIOUS_TEXT:", settings.speech_condition_on_previous_text)
    print("HF_ENDPOINT:", settings.hf_endpoint)
    print("HF_HUB_DOWNLOAD_TIMEOUT:", settings.hf_hub_download_timeout)
    print("UPLOAD_DIR:", settings.upload_dir)
    print("SESSION_DIR:", settings.session_dir)
    print("AUDIO_DIR:", settings.audio_dir)
    print("RECORD_DIR:", settings.record_dir)


if __name__ == "__main__":
    main()
