import argparse
import json
import os
from pathlib import Path
from uuid import uuid4

import _bootstrap  # noqa: F401

from backend.config import load_settings
from backend.models.interview import InterviewState
from backend.models.material import FileType, MaterialParseResult, ParseMethod
from backend.services.answer_service import AnswerService
from backend.services.document_parser import parse_document
from backend.services.file_detector import detect_file_type
from backend.services.interview_engine import create_initial_state
from backend.services.ocr_service import OCRClient
from backend.services.profile_service import ProfileService
from backend.services.question_service import QuestionService
from backend.services.report_service import ReportService
from backend.services.speech_service import SpeechClient
from backend.services.state_manager import apply_state_delta, can_finish
from backend.services.tts_service import TTSClient


def main() -> None:
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    parser = argparse.ArgumentParser()
    parser.add_argument("--material", default="samples/sample_material.txt", help="材料路径，支持 txt/pdf/docx/png/jpg")
    parser.add_argument("--audio", default="", help="用户回答音频路径；不传则使用 sample answer")
    parser.add_argument("--scenario", default="job", choices=["job", "academic", "unknown"])
    parser.add_argument("--target", default="研究生申请")
    parser.add_argument("--tts", action="store_true", help="生成面试官问题语音")
    parser.add_argument("--verbose", action="store_true", help="打印完整 JSON；默认只打印摘要")
    args = parser.parse_args()

    settings = load_settings()
    material_text, parse_result = load_material_text(Path(args.material), settings)
    profile = ProfileService(settings).extract(material_text, scenario=args.scenario)
    state = create_initial_state(settings, focus=profile.get("interview_focus") or [])
    session = {
        "session_id": uuid4().hex,
        "scenario": args.scenario,
        "target_hint": args.target,
        "profile": profile,
        "state": state.model_dump(),
        "history": [],
        "finished": False,
    }

    question = QuestionService(settings).generate(session)
    state.question_count += 1
    state = apply_state_delta(state, question.get("state_delta") or {})
    session["state"] = state.model_dump()

    tts_result = None
    if args.tts:
        tts_output = settings.audio_dir / f"{session['session_id']}-q1.mp3"
        tts_result = TTSClient(settings).synthesize(question["question"], tts_output)

    if args.audio:
        speech_result = SpeechClient(settings).transcribe(args.audio)
        answer_text = speech_result.get("text") or ""
        if not answer_text:
            raise SystemExit(f"语音识别没有得到文本: {speech_result}")
    else:
        speech_result = {"provider": "manual_sample", "text": None}
        answer_text = (
            "我主要负责数据清洗、BERT 微调和错误样本分析。"
            "数据集大约有 5000 条样本，使用 F1-score 作为主要指标，并和 baseline 做了对比。"
        )

    analysis = AnswerService(settings).analyze(session, answer_text)
    state = apply_state_delta(InterviewState(**session["state"]), analysis.get("state_delta") or {})
    session["state"] = state.model_dump()
    session["history"].append({"question": question, "answer": answer_text, "analysis": analysis})

    next_question = None
    if not can_finish(state):
        next_question = QuestionService(settings).generate(session)
        state.question_count += 1
        state = apply_state_delta(state, next_question.get("state_delta") or {})
        session["state"] = state.model_dump()
        session["history"].append({"question": next_question, "answer": None, "analysis": None})

    report = ReportService(settings).generate(session)
    output = {
        "parse_result": parse_result,
        "profile_summary": {
            "scenario": profile.get("scenario"),
            "skills": profile.get("skills", [])[:8],
            "experience_count": len(profile.get("experience_blocks") or []),
            "focus": profile.get("interview_focus", [])[:6],
        },
        "question": question,
        "tts_result": tts_result,
        "speech_result": speech_result,
        "answer_text": answer_text,
        "analysis": analysis,
        "state": session["state"],
        "next_question": next_question,
        "report": report,
    }
    if args.verbose:
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return

    summary = {
        "material": parse_result,
        "profile_summary": output["profile_summary"],
        "question": question.get("question"),
        "answer_text_length": len(answer_text),
        "answer_preview": answer_text[:300],
        "analysis": {
            "clarity": analysis.get("clarity"),
            "depth": analysis.get("depth"),
            "relevance": analysis.get("relevance"),
            "evidence": analysis.get("evidence"),
            "problems": analysis.get("problems", [])[:5],
            "good_points": analysis.get("good_points", [])[:5],
            "suggested_improvement": analysis.get("suggested_improvement"),
        },
        "state": output["state"],
        "next_question": (next_question or {}).get("question") if next_question else None,
        "report_summary": {
            "overall_score": report.get("overall_score"),
            "summary": report.get("summary"),
            "next_practice_plan": report.get("next_practice_plan", [])[:3],
        },
        "tts_audio_path": (tts_result or {}).get("audio_path") if tts_result else None,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def load_material_text(path: Path, settings) -> tuple[str, dict]:
    if path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8-sig")
        return text, {
            "file_name": path.name,
            "file_type": "txt",
            "parse_method": "text",
            "raw_text_length": len(text),
            "warnings": [],
        }

    file_type = detect_file_type(path)
    if file_type == FileType.IMAGE:
        ocr = OCRClient(settings).image_to_text(path)
        parse_result = MaterialParseResult(
            file_name=path.name,
            file_type=FileType.IMAGE,
            parse_method=ParseMethod.OCR,
            raw_text=ocr.get("text", ""),
            confidence=ocr.get("confidence"),
            warnings=ocr.get("warnings", []),
        )
    else:
        parse_result = parse_document(path)

    return parse_result.raw_text, {
        "file_name": parse_result.file_name,
        "file_type": parse_result.file_type,
        "parse_method": parse_result.parse_method,
        "raw_text_length": len(parse_result.raw_text),
        "warnings": parse_result.warnings,
    }


if __name__ == "__main__":
    main()
