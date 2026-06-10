from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import ensure_storage, load_settings
from backend.models.interview import InterviewState
from backend.models.material import FileType, MaterialParseResult, ParseMethod
from backend.services.answer_service import AnswerService
from backend.services.document_parser import parse_document
from backend.services.file_detector import detect_file_type
from backend.services.interview_engine import create_initial_state
from backend.services.llm_client import LLMClient
from backend.services.material_cache import MaterialCache
from backend.services.ocr_service import OCRClient
from backend.services.profile_service import ProfileService
from backend.services.question_service import QuestionService
from backend.services.report_service import ReportService
from backend.services.reward_service import apply_rewards
from backend.services.session_store import SessionStore
from backend.services.speech_service import SpeechClient
from backend.services.state_manager import apply_state_delta, can_finish, should_auto_continue
from backend.services.tts_service import TTSClient


settings = load_settings()
ensure_storage(settings)
session_store = SessionStore(settings)
material_cache = MaterialCache(settings)

app = FastAPI(title="AI Mock Interviewer", version="0.1.0")

frontend_dir = settings.upload_dir.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
app.mount("/media/audio", StaticFiles(directory=settings.audio_dir), name="audio")


def _audio_url(result: dict | None) -> str | None:
    if not result:
        return None
    audio_path = result.get("audio_path")
    if not audio_path:
        return None
    return f"/media/audio/{Path(audio_path).name}"


def _synthesize_optional(session_id: str, text: str, state: dict | None = None, language: str | None = None) -> dict | None:
    if settings.tts_provider.lower() == "disabled":
        return None
    output_path = settings.audio_dir / f"{session_id}-{uuid4().hex}-question.mp3"
    style = dict(state or {})
    if language:
        style["language"] = language
    result = TTSClient(settings).synthesize(text, output_path, style=style)
    result["audio_url"] = _audio_url(result)
    return result


def _correct_speech_for_session(session_id: str, speech: dict) -> dict:
    if not settings.speech_llm_correction:
        speech["llm_correction"] = {"enabled": False}
        return speech
    if not settings.deepseek_api_key and settings.llm_provider.lower() == "deepseek":
        speech["llm_correction"] = {"enabled": False, "warning": "Missing DEEPSEEK_API_KEY."}
        return speech

    raw_text = (speech.get("raw_text") or speech.get("text") or "").strip()
    normalized_text = (speech.get("text") or "").strip()
    if not normalized_text:
        speech["llm_correction"] = {"enabled": False, "warning": "Empty transcript."}
        return speech

    try:
        session = session_store.load(session_id)
        correction = LLMClient(settings).correct_transcript(session, raw_text, normalized_text)
    except Exception as exc:
        speech.setdefault("warnings", []).append(f"LLM transcript correction failed: {exc}")
        speech["llm_correction"] = {"enabled": True, "error": str(exc)}
        return speech

    corrected_text = str(correction.get("corrected_text") or "").strip()
    if corrected_text:
        speech["pre_llm_text"] = normalized_text
        speech["text"] = corrected_text
    speech["llm_correction"] = {
        "enabled": True,
        "changed_terms": correction.get("changed_terms") or [],
        "confidence": correction.get("confidence"),
    }
    return speech


def _answer_session(session_id: str, answer_text: str) -> dict:
    try:
        session = session_store.load(session_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc

    if session.get("finished"):
        raise HTTPException(status_code=400, detail="Session already finished")

    analysis = AnswerService(settings).analyze(session, answer_text)
    state = InterviewState(**session["state"])
    state = apply_state_delta(state, analysis.get("state_delta") or {})
    rewards, reward_delta = apply_rewards(session, analysis, state)
    state = apply_state_delta(state, reward_delta)
    session["state"] = state.model_dump()

    if session["history"] and session["history"][-1].get("answer") is None:
        session["history"][-1]["answer"] = answer_text
        session["history"][-1]["analysis"] = analysis
        session["history"][-1]["rewards"] = rewards
    else:
        session["history"].append({"question": None, "answer": answer_text, "analysis": analysis, "rewards": rewards})

    next_question = None
    tts = None
    if should_auto_continue(state):
        next_question = QuestionService(settings).generate(session)
        state.question_count += 1
        state = apply_state_delta(state, next_question.get("state_delta") or {})
        session["state"] = state.model_dump()
        session["history"].append({"question": next_question, "answer": None, "analysis": None})
        if next_question.get("question"):
            try:
                tts = _synthesize_optional(session_id, next_question["question"], session["state"], session.get("language"))
            except Exception as exc:
                tts = {"audio_url": None, "warnings": [str(exc)]}

    session_store.save(session)
    return {
        "analysis": analysis,
        "rewards": rewards,
        "state": session["state"],
        "next_question": next_question,
        "tts": tts,
        "can_finish": can_finish(InterviewState(**session["state"])),
    }


@app.get("/")
def index() -> FileResponse:
    index_path = frontend_dir / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend not found")
    return FileResponse(index_path)


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_provider": settings.llm_provider,
        "tts_provider": settings.tts_provider,
        "ocr_provider": settings.ocr_provider,
        "speech_provider": settings.speech_provider,
        "speech_model": settings.speech_model,
    }


@app.get("/api/records")
def list_records() -> dict:
    return {"records": session_store.list_records()}


@app.get("/api/records/{session_id}")
def get_record(session_id: str) -> dict:
    try:
        return session_store.load(session_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Record not found") from exc


@app.delete("/api/records/{session_id}")
def delete_record(session_id: str) -> dict:
    return {"deleted": session_store.delete(session_id)}


@app.delete("/api/records")
def clear_records() -> dict:
    return {"deleted": session_store.clear()}


@app.get("/api/material/cache")
def list_material_cache() -> dict:
    return {"materials": material_cache.list()}


@app.get("/api/material/cache/{material_id}")
def get_material_cache(material_id: str) -> dict:
    try:
        return material_cache.load(material_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Material cache not found") from exc


@app.delete("/api/material/cache")
def clear_material_cache() -> dict:
    return {"deleted": material_cache.clear()}


@app.delete("/api/material/cache/{material_id}")
def delete_material_cache(material_id: str) -> dict:
    return {"deleted": material_cache.delete(material_id)}


@app.post("/api/material/upload")
async def upload_material(request: Request) -> dict:
    try:
        form = await request.form()
    except AssertionError as exc:
        raise HTTPException(status_code=500, detail="缺少 python-multipart，无法处理浏览器文件上传。") from exc

    file = form.get("file")
    scenario_value = form.get("scenario")
    scenario = str(scenario_value) if scenario_value else None
    if file is None or not hasattr(file, "read"):
        raise HTTPException(status_code=400, detail="缺少上传字段 file")

    file_id = uuid4().hex
    file_name = getattr(file, "filename", "") or ""
    suffix = Path(file_name).suffix
    save_path = settings.upload_dir / f"{file_id}{suffix}"
    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"文件超过 {settings.max_upload_mb} MB")
    save_path.write_bytes(content)

    file_type = detect_file_type(save_path)
    if file_type == FileType.IMAGE:
        ocr_result = OCRClient(settings).image_to_text(save_path)
        parse_result = MaterialParseResult(
            file_id=file_id,
            file_name=file_name or save_path.name,
            file_type=FileType.IMAGE,
            parse_method=ParseMethod.OCR,
            raw_text=ocr_result["text"],
            confidence=ocr_result["confidence"],
            warnings=ocr_result.get("warnings", []),
        )
    else:
        parse_result = parse_document(save_path, file_id=file_id)
        parse_result.file_name = file_name or save_path.name

    profile = None
    if parse_result.raw_text.strip():
        profile = ProfileService(settings).extract(parse_result.raw_text, scenario=scenario)

    payload = {
        "material_id": file_id,
        "scenario": scenario,
        "parse_result": parse_result.model_dump(),
        "profile": profile,
    }
    if profile:
        material_cache.save(file_id, payload)
    return payload


@app.post("/api/material/upload-bytes")
async def upload_material_bytes(request: Request) -> dict:
    file_name = request.query_params.get("filename") or f"material-{uuid4().hex}.txt"
    scenario = request.query_params.get("scenario")
    content = await request.body()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"文件超过 {settings.max_upload_mb} MB")

    file_id = uuid4().hex
    suffix = Path(file_name).suffix
    save_path = settings.upload_dir / f"{file_id}{suffix}"
    save_path.write_bytes(content)

    file_type = detect_file_type(save_path)
    if file_type == FileType.IMAGE:
        ocr_result = OCRClient(settings).image_to_text(save_path)
        parse_result = MaterialParseResult(
            file_id=file_id,
            file_name=file_name,
            file_type=FileType.IMAGE,
            parse_method=ParseMethod.OCR,
            raw_text=ocr_result["text"],
            confidence=ocr_result["confidence"],
            warnings=ocr_result.get("warnings", []),
        )
    else:
        parse_result = parse_document(save_path, file_id=file_id)
        parse_result.file_name = file_name

    profile = None
    if parse_result.raw_text.strip():
        profile = ProfileService(settings).extract(parse_result.raw_text, scenario=scenario)

    payload = {
        "material_id": file_id,
        "scenario": scenario,
        "parse_result": parse_result.model_dump(),
        "profile": profile,
    }
    if profile:
        material_cache.save(file_id, payload)
    return payload


@app.post("/api/material/parse-local")
async def parse_local_material(payload: dict) -> dict:
    path_value = payload.get("path")
    if not path_value:
        raise HTTPException(status_code=400, detail="缺少 path")

    file_path = Path(path_value)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    scenario = payload.get("scenario")
    file_id = uuid4().hex
    file_type = detect_file_type(file_path)
    if file_type == FileType.IMAGE:
        ocr_result = OCRClient(settings).image_to_text(file_path)
        parse_result = MaterialParseResult(
            file_id=file_id,
            file_name=file_path.name,
            file_type=FileType.IMAGE,
            parse_method=ParseMethod.OCR,
            raw_text=ocr_result["text"],
            confidence=ocr_result["confidence"],
            warnings=ocr_result.get("warnings", []),
        )
    else:
        parse_result = parse_document(file_path, file_id=file_id)

    profile = None
    if parse_result.raw_text.strip():
        profile = ProfileService(settings).extract(parse_result.raw_text, scenario=scenario)

    payload = {
        "material_id": file_id,
        "scenario": scenario,
        "parse_result": parse_result.model_dump(),
        "profile": profile,
    }
    if profile:
        material_cache.save(file_id, payload)
    return payload


@app.post("/api/interview/start")
async def start_interview(payload: dict) -> dict:
    profile = payload.get("profile")
    if not profile:
        raise HTTPException(status_code=400, detail="Missing profile")

    scenario = payload.get("scenario") or profile.get("scenario") or "unknown"
    target_hint = payload.get("target_hint") or ""
    focus = profile.get("interview_focus") or []
    mode = payload.get("mode") or "mixed"
    persona = payload.get("persona") or "tech_lead"
    language = payload.get("language") or "zh"
    state = create_initial_state(
        settings,
        focus=focus,
        min_questions=payload.get("min_questions"),
        max_questions=payload.get("max_questions"),
        mode=mode,
        persona=persona,
    )
    session_id = uuid4().hex
    session = {
        "session_id": session_id,
        "scenario": scenario,
        "target_hint": target_hint,
        "mode": mode,
        "persona": persona,
        "language": language,
        "mechanics": {"combo": 0, "last_avg": None, "events": []},
        "profile": profile,
        "state": state.model_dump(),
        "history": [],
        "finished": False,
    }

    question = QuestionService(settings).generate(session)
    question_text = str(question.get("question") or "").strip()
    if not question_text or question_text in {"{}", "[]", "None"}:
        question = {
            "question": "请先做一个简短的自我介绍，并说明你最希望我关注哪一段经历。",
            "question_type": "opening",
            "difficulty": 2,
            "expected_points": ["当前背景", "核心经历", "目标方向", "个人优势"],
            "reason": "Fallback opening question.",
            "state_delta": {},
        }
    if str(language).lower().startswith("en") and question.get("reason") == "Fallback opening question.":
        question.update(
            {
                "question": "Please give me a concise self-introduction and tell me which experience you want me to focus on first.",
                "expected_points": ["background", "core experience", "target direction", "personal strengths"],
            }
        )
    state.question_count += 1
    state = apply_state_delta(state, question.get("state_delta") or {})
    session["state"] = state.model_dump()
    session["history"].append({"question": question, "answer": None, "analysis": None})
    tts = None
    if payload.get("auto_tts", True) and question.get("question"):
        try:
            tts = _synthesize_optional(session_id, question["question"], session["state"], language)
        except Exception as exc:
            tts = {"audio_url": None, "warnings": [str(exc)]}
    session_store.save(session)

    return {
        "session_id": session_id,
        "state": session["state"],
        "question": question,
        "tts": tts,
        "can_finish": can_finish(state),
    }


@app.post("/api/interview/{session_id}/answer")
async def submit_answer(session_id: str, payload: dict) -> dict:
    answer_text = (payload.get("answer_text") or "").strip()
    if not answer_text:
        raise HTTPException(status_code=400, detail="Missing answer_text")

    return _answer_session(session_id, answer_text)


@app.post("/api/interview/{session_id}/finish")
async def finish_interview(session_id: str) -> dict:
    try:
        session = session_store.load(session_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc

    report = ReportService(settings).generate(session)
    session["finished"] = True
    session["report"] = report
    session_store.save(session)
    return {"report": report}


@app.post("/api/interview/{session_id}/tts")
async def synthesize_question(session_id: str, payload: dict) -> dict:
    text = (payload.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Missing text")

    output_path = settings.audio_dir / f"{session_id}-{uuid4().hex}-question.mp3"
    try:
        style = dict(payload.get("state") or {})
        try:
            session = session_store.load(session_id)
            style.setdefault("language", session.get("language"))
        except FileNotFoundError:
            pass
        result = TTSClient(settings).synthesize(text, output_path, style=style)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    result["audio_url"] = _audio_url(result)
    return result


@app.post("/api/interview/{session_id}/audio")
async def transcribe_audio(session_id: str, request: Request) -> dict:
    try:
        form = await request.form()
    except AssertionError as exc:
        raise HTTPException(status_code=500, detail="缺少 python-multipart，无法处理浏览器音频上传。") from exc

    file = form.get("file")
    if file is None or not hasattr(file, "read"):
        raise HTTPException(status_code=400, detail="缺少上传字段 file")

    file_name = getattr(file, "filename", "") or ""
    suffix = Path(file_name).suffix or ".webm"
    audio_path = settings.audio_dir / f"{session_id}-{uuid4().hex}{suffix}"
    audio_path.write_bytes(await file.read())
    session = session_store.load(session_id)
    speech = SpeechClient(settings).transcribe(audio_path, language=session.get("language") or settings.speech_language)
    return _correct_speech_for_session(session_id, speech)


@app.post("/api/interview/{session_id}/audio-bytes")
async def transcribe_audio_bytes(session_id: str, request: Request) -> dict:
    file_name = request.query_params.get("filename") or "answer.webm"
    suffix = Path(file_name).suffix or ".webm"
    audio_path = settings.audio_dir / f"{session_id}-{uuid4().hex}{suffix}"
    audio_path.write_bytes(await request.body())
    session = session_store.load(session_id)
    speech = SpeechClient(settings).transcribe(audio_path, language=session.get("language") or settings.speech_language)
    return _correct_speech_for_session(session_id, speech)


@app.post("/api/interview/{session_id}/voice-answer-bytes")
async def voice_answer_bytes(session_id: str, request: Request) -> dict:
    file_name = request.query_params.get("filename") or "answer.webm"
    suffix = Path(file_name).suffix or ".webm"
    audio_path = settings.audio_dir / f"{session_id}-{uuid4().hex}{suffix}"
    audio_path.write_bytes(await request.body())
    session = session_store.load(session_id)
    speech = SpeechClient(settings).transcribe(audio_path, language=session.get("language") or settings.speech_language)
    speech = _correct_speech_for_session(session_id, speech)
    answer_text = (speech.get("text") or "").strip()
    if not answer_text:
        raise HTTPException(status_code=422, detail={"message": "Speech transcription is empty", "speech": speech})
    result = _answer_session(session_id, answer_text)
    result["speech"] = speech
    return result
