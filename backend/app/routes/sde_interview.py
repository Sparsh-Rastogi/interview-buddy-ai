from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.ai.SdeInterviewer import get_next_question, start_session
from app.utils.redis_client import get_session, update_session

router = APIRouter()

CORE_CS_LITERAL = Literal["OS", "OOPS", "DBMS", "System Design"]


class StyleWeights(BaseModel):
    objective: int = Field(50, ge=0, le=100)
    subjective: int = Field(25, ge=0, le=100)
    elaborative: int = Field(25, ge=0, le=100)


class SdeStartRequest(BaseModel):
    session_id: str
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    duration: int = 30
    num_questions: int = Field(12, ge=10, le=50)
    projects_weight: int = Field(34, ge=0, le=100)
    dsa_weight: int = Field(33, ge=0, le=100)
    core_cs_weight: int = Field(33, ge=0, le=100)
    core_cs_topics: list[CORE_CS_LITERAL] = ["OS", "OOPS", "DBMS", "System Design"]
    default_style_weights: StyleWeights = StyleWeights()
    topic_style_weights: dict[str, StyleWeights] = Field(default_factory=dict)


class SdeAnswerRequest(BaseModel):
    session_id: str
    answer: str


def _normalize_topic_weights(p: int, d: int, c: int) -> tuple[int, int, int]:
    total = p + d + c
    if total <= 0:
        return 34, 33, 33
    if total == 100:
        return p, d, c
    p, d, c = round(p * 100 / total), round(d * 100 / total), round(c * 100 / total)
    drift = 100 - (p + d + c)
    return p + drift, d, c


def _style_to_dict(sw: StyleWeights) -> dict[str, int]:
    return {
        "objective": sw.objective,
        "subjective": sw.subjective,
        "elaborative": sw.elaborative,
    }


@router.post("/api/sde-interview/start")
async def sde_start_interview(body: SdeStartRequest):
    session = get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found. Upload resume first.")

    parsed_resume = session.get("parsed_resume", {})
    pw, dw, cw = _normalize_topic_weights(
        body.projects_weight,
        body.dsa_weight,
        body.core_cs_weight,
    )

    topic_styles = {k: _style_to_dict(v) for k, v in body.topic_style_weights.items()}

    try:
        result = start_session(
            candidate_name=parsed_resume.get("candidate_name", "Candidate"),
            difficulty=body.difficulty,
            projects_weight=pw,
            dsa_weight=dw,
            core_cs_weight=cw,
            core_cs_topics=list(body.core_cs_topics),
            resume_data=parsed_resume,
            max_questions=body.num_questions,
            session_id=body.session_id,
            default_style_weights=_style_to_dict(body.default_style_weights),
            topic_style_weights=topic_styles,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e)) from e

    session["ai_state"] = result.get("state", result)
    session["questions_asked"] = [result.get("question", "")]
    session["num_questions"] = body.num_questions
    session["is_done"] = False
    session["interview_mode"] = "sde"
    session["sde_weights"] = {
        "projects": pw,
        "dsa": dw,
        "core_cs": cw,
        "core_cs_topics": list(body.core_cs_topics),
        "default_style_weights": _style_to_dict(body.default_style_weights),
        "topic_style_weights": topic_styles,
    }

    update_session(body.session_id, session)

    return {
        "session_id": body.session_id,
        "first_question": result.get("question", ""),
        "topic": result.get("topic", ""),
        "subtopic": result.get("subtopic", ""),
    }


@router.post("/api/sde-interview/answer")
async def sde_submit_answer(body: SdeAnswerRequest):
    session = get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.get("is_done"):
        return {"next_question": None, "is_done": True, "topic": None, "subtopic": None}

    ai_state = session.get("ai_state")
    if not ai_state or ai_state.get("mode") != "sde":
        raise HTTPException(status_code=400, detail="SDE interview not started")

    try:
        result = get_next_question(
            session_id=body.session_id,
            candidate_answer=body.answer,
            session_state=ai_state,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e)) from e

    if "state" not in result or "status" not in result:
        raise HTTPException(status_code=500, detail="Invalid AI response")

    session["ai_state"] = result.get("state", {})
    is_done = result.get("status") in ("ended", "closing")
    session["is_done"] = is_done

    if not is_done:
        session["questions_asked"].append(result.get("question", ""))

    update_session(body.session_id, session)

    return {
        "next_question": None if is_done else result.get("question", ""),
        "is_done": is_done,
        "topic": result.get("topic"),
        "subtopic": result.get("subtopic"),
    }


@router.get("/api/sde-interview/topics")
async def list_sde_topics():
    from app.ai.topic_bank import list_available_topics

    return {"topics": list_available_topics()}
