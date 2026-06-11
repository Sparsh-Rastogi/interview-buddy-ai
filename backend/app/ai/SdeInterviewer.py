"""
SDE interview engine: weighted topics + v2 JSON cues + probabilistic question styles.
"""

from __future__ import annotations

import re
import time
import uuid
from typing import Any

from app.ai.Interviewer import (
    _SCALE_THRESHOLD,
    _detect_end_signal,
    _difficulty_step_down,
    _difficulty_step_up,
    _groq_chat,
    _score_answer_heuristic,
)
from app.ai.prompts import Difficulty, get_closing_system_addendum, get_sde_system_prompt
from app.ai.topic_bank import (
    build_topic_weights,
    pick_interview_slot,
    pick_topic_key,
)

_SUBTOPIC_ROTATE_AFTER = 3


def _call_llm(system_prompt: str, conversation: list[dict]) -> str:
    messages = [{"role": "system", "content": system_prompt}]
    for msg in conversation:
        role = "assistant" if msg["role"] == "model" else msg["role"]
        messages.append({"role": role, "content": msg["content"]})

    content = _groq_chat(messages, temperature=0.7, max_tokens=300)
    if not content:
        return "Can you elaborate on your previous answer?"
    return content.strip()


def _assign_slot(state: dict, exclude_topic: str | None = None) -> dict[str, Any]:
    topic_key = pick_topic_key(state["topic_weights"], exclude=exclude_topic)
    slot = pick_interview_slot(
        topic_key=topic_key,
        difficulty=state["difficulty"],
        resume_data=state.get("resume_data"),
        default_style_weights=state.get("default_style_weights"),
        per_topic_style_weights=state.get("topic_style_weights"),
    )
    state["current_slot"] = slot
    state["subtopic_turns"] = 0
    state.pop("follow_up_mode", None)
    return slot


def _advance_after_answer(state: dict, score: int) -> dict[str, Any]:
    state["subtopic_turns"] = state.get("subtopic_turns", 0) + 1

    if state["subtopic_turns"] >= _SUBTOPIC_ROTATE_AFTER:
        return _assign_slot(state)

    state["follow_up_mode"] = "deepen" if score >= 7 else "probe"
    return state["current_slot"]


def _build_system_prompt(state: dict, closing: bool = False) -> str:
    slot = state.get("current_slot") or {}
    mode = state.get("follow_up_mode")

    follow = None
    if mode == "deepen":
        follow = (
            "Candidate answered well. Ask a harder LLM-generated follow-up "
            "on the SAME cue area — do not switch topic or style."
        )
    elif mode == "probe":
        follow = (
            "Answer was weak or incomplete. Cross-examine with an LLM-generated "
            "follow-up on the SAME cue area."
        )

    prompt = get_sde_system_prompt(
        difficulty=slot.get("difficulty", state["difficulty"]),
        candidate_name=state["candidate_name"],
        topic=slot.get("topic_display", ""),
        subtopic=slot.get("subtopic_name", ""),
        question_style=slot.get("question_style", "objective"),
        seed_cue=slot.get("seed_cue", ""),
        usage_note=slot.get("usage_note", ""),
        follow_up_hint=follow,
        weights=state.get("weight_config"),
    )

    if closing:
        prompt += get_closing_system_addendum(state["candidate_name"])

    return prompt


def _generate_question(state: dict, closing: bool = False) -> str:
    system_prompt = _build_system_prompt(state, closing=closing)
    conversation = state.get("conversation") or []

    if not conversation:
        bootstrap = (
            "Open the interview. Greet briefly, name the topic area, "
            "and ask ONE question based on the seed cue. Do not read the cue verbatim."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": bootstrap},
        ]
        content = _groq_chat(messages, temperature=0.7, max_tokens=300)
        return (content or "Tell me about your experience in this area.").strip()

    return _call_llm(system_prompt, conversation)


def start_session(
    candidate_name: str,
    difficulty: Difficulty = "medium",
    projects_weight: int = 34,
    dsa_weight: int = 33,
    core_cs_weight: int = 33,
    core_cs_topics: list[str] | None = None,
    resume_data: dict | None = None,
    max_questions: int = 12,
    session_id: str | None = None,
    default_style_weights: dict[str, int] | None = None,
    topic_style_weights: dict[str, dict[str, int]] | None = None,
) -> dict[str, Any]:

    sid = session_id or str(uuid.uuid4())
    if core_cs_topics is None:
        core_cs_topics = ["OS", "OOPS", "DBMS", "System Design"]

    topic_weights = build_topic_weights(
        projects_weight, dsa_weight, core_cs_weight, core_cs_topics
    )

    state: dict[str, Any] = {
        "session_id": sid,
        "mode": "sde",
        "candidate_name": candidate_name,
        "resume_data": resume_data,
        "difficulty": difficulty,
        "weight_config": {
            "projects": projects_weight,
            "dsa": dsa_weight,
            "core_cs": core_cs_weight,
        },
        "default_style_weights": default_style_weights or {
            "objective": 50,
            "subjective": 25,
            "elaborative": 25,
        },
        "topic_style_weights": topic_style_weights or {},
        "core_cs_topics": core_cs_topics,
        "topic_weights": topic_weights,
        "current_slot": None,
        "subtopic_turns": 0,
        "conversation": [],
        "questions_asked": [],
        "consecutive_correct": 0,
        "consecutive_wrong": 0,
        "status": "active",
        "started_at": time.time(),
        "question_count": 0,
        "max_questions": max_questions,
    }

    slot = _assign_slot(state)
    opening = _generate_question(state)

    state["conversation"].append({"role": "model", "content": opening})
    state["questions_asked"].append(opening)
    state["question_count"] = 1

    return {
        "session_id": sid,
        "question": opening,
        "topic": slot["topic_display"],
        "subtopic": slot["subtopic_name"],
        "difficulty": difficulty,
        "question_number": 1,
        "status": "active",
        "state": state,
    }


def get_next_question(
    session_id: str,
    candidate_answer: str,
    session_state: dict[str, Any],
) -> dict[str, Any]:

    state = session_state

    if state.get("status") == "ended":
        return {"status": "ended", "state": state}

    state["conversation"].append({"role": "user", "content": candidate_answer})

    last_question = state["questions_asked"][-1]
    slot = state.get("current_slot") or {}

    score = _score_answer_heuristic(
        candidate_answer,
        question=last_question,
        difficulty=state["difficulty"],
        domain=slot.get("topic_key", "DSA"),
    )

    if score >= 7:
        state["consecutive_correct"] += 1
        state["consecutive_wrong"] = 0
    elif score <= 3:
        state["consecutive_wrong"] += 1
        state["consecutive_correct"] = 0

    if state["consecutive_correct"] >= _SCALE_THRESHOLD:
        state["difficulty"] = _difficulty_step_up(state["difficulty"])
        state["consecutive_correct"] = 0

    if state["consecutive_wrong"] >= _SCALE_THRESHOLD:
        state["difficulty"] = _difficulty_step_down(state["difficulty"])
        state["consecutive_wrong"] = 0

    slot = _advance_after_answer(state, score)

    closing = state["question_count"] >= state["max_questions"] - 2
    reply = _generate_question(state, closing=closing)
    clean_reply = re.sub(r"\[INTERNAL:.*?\]", "", reply).strip()
    state.pop("follow_up_mode", None)

    if _detect_end_signal(clean_reply):
        state["status"] = "ended"

    state["conversation"].append({"role": "model", "content": clean_reply})
    state["questions_asked"].append(clean_reply)
    state["question_count"] += 1

    return {
        "session_id": session_id,
        "question": clean_reply,
        "topic": slot.get("topic_display", ""),
        "subtopic": slot.get("subtopic_name", ""),
        "difficulty": state["difficulty"],
        "question_number": state["question_count"],
        "status": state["status"],
        "state": state,
    }
