from __future__ import annotations

import json
from pathlib import Path
from urllib import error, request

from backend.config import Settings


class TTSClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def synthesize(self, text: str, output_path: str | Path | None = None, style: dict | None = None) -> dict:
        provider = self.settings.tts_provider.lower()
        if provider == "disabled":
            return {
                "audio_path": None,
                "provider": "disabled",
                "warnings": ["TTS_PROVIDER=disabled，面试官语音合成尚未启用。"],
            }
        if provider == "minimax":
            return self._minimax_tts(text, output_path, style or {})
        return {
            "audio_path": None,
            "provider": provider,
            "warnings": [f"TTS 供应商 {provider} 的适配器尚未实现。"],
        }

    def _minimax_tts(self, text: str, output_path: str | Path | None, style: dict) -> dict:
        if not self.settings.minimax_api_key:
            raise ValueError("缺少 MINIMAX_API_KEY，请在 .env 中配置。")
        if not self.settings.minimax_voice_id:
            raise ValueError("缺少 MINIMAX_VOICE_ID，请在 .env 中配置一个 MiniMax 音色 ID。")

        voice_style = _voice_style(style)
        url = self.settings.minimax_base_url.rstrip("/") + "/t2a_v2"
        payload = {
            "model": self.settings.minimax_tts_model,
            "text": text[:10000],
            "stream": False,
            "language_boost": "English" if str(style.get("language") or "").lower().startswith("en") else "Chinese",
            "output_format": "hex",
            "voice_setting": {
                "voice_id": self.settings.minimax_voice_id,
                "speed": voice_style["speed"],
                "vol": voice_style["vol"],
                "pitch": voice_style["pitch"],
                "emotion": voice_style["emotion"],
            },
            "audio_setting": {
                "sample_rate": 32000,
                "bitrate": 128000,
                "format": "mp3",
                "channel": 1,
            },
        }
        req = request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.minimax_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=90) as response:
                result = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"MiniMax TTS HTTP {exc.code}: {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"MiniMax TTS 请求失败: {exc}") from exc

        audio_hex = ((result.get("data") or {}).get("audio") or "").strip()
        if not audio_hex:
            base_resp = result.get("base_resp") or {}
            status_code = base_resp.get("status_code")
            status_msg = base_resp.get("status_msg")
            if status_code:
                raise RuntimeError(f"MiniMax TTS 失败: {status_code} {status_msg}")
            raise RuntimeError(f"MiniMax TTS 未返回音频: {result}")

        if output_path is None:
            output_path = self.settings.audio_dir / "tts-output.mp3"
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(bytes.fromhex(audio_hex))
        return {
            "audio_path": str(output),
            "provider": "minimax",
            "model": self.settings.minimax_tts_model,
            "extra_info": result.get("extra_info") or {},
            "style": voice_style,
            "warnings": [],
        }


def _voice_style(style: dict) -> dict:
    pressure = int(style.get("pressure") or 35)
    skepticism = int(style.get("skepticism") or 40)
    mood = int(style.get("mood") or 60)
    interest = int(style.get("interest") or 70)
    strictness = int(style.get("strictness") or 55)

    if pressure >= 72 or strictness >= 76:
        return {"speed": 1.14, "vol": 1.08, "pitch": -2, "emotion": "angry"}
    if skepticism >= 68:
        return {"speed": 0.96, "vol": 1.04, "pitch": -2, "emotion": "neutral"}
    if interest >= 82 and mood >= 60:
        return {"speed": 1.04, "vol": 1.04, "pitch": 1, "emotion": "happy"}
    if mood >= 72:
        return {"speed": 1.0, "vol": 1.02, "pitch": 1, "emotion": "happy"}
    if mood <= 38:
        return {"speed": 0.94, "vol": 0.98, "pitch": -1, "emotion": "neutral"}
    return {"speed": 0.99, "vol": 1.0, "pitch": 0, "emotion": "neutral"}
