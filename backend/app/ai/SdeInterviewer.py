"""
SDE interview engine: weighted topic selection + JSON question banks.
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
    pick_subtopic_and_question,
    pick_topic_key,
)

_END_SIGNAL = "that wraps up our session for today"
# Questions on the same subtopic before rotating to a weighted new topic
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
    weights = state["topic_weights"]
    topic_key = pick_topic_key(weights, exclude=exclude_topic)
    slot = pick_subtopic_and_question(topic_key)
    state["current_slot"] = slot
    state["cross_index"] = 0
    state["subtopic_turns"] = 0
    state.pop("deepen_same_subtopic", None)
    return slot


def _advance_after_answer(state: dict, score: int) -> dict[str, Any]:
    """Stay on subtopic for cross/deep follow-ups; rotate after N turns."""
    slot = state.get("current_slot") or {}
    state["subtopic_turns"] = state.get("subtopic_turns", 0) + 1

    if state["subtopic_turns"] >= _SUBTOPIC_ROTATE_AFTER:
        return _assign_slot(state)

    cross = slot.get("cross_questions") or []
    idx = state.get("cross_index", 0)

    if idx < len(cross):
        state["cross_index"] = idx + 1
        slot = {**slot, "seed_question": cross[idx]}
        state["current_slot"] = slot
        return slot

    if score >= 7:
        state["deepen_same_subtopic"] = True
    state["current_slot"] = slot
    return slot


def _opening_message(candidate_name: str, slot: dict) -> str:
    return (
        f"Hi {candidate_name}, I'm Aria. We'll run an SDE mock interview today.\n\n"
        f"Starting with **{slot['topic_display']}** — {slot['subtopic_name']}.\n\n"
        f"{slot['seed_question']}"
    )


def _build_system_prompt(state: dict, closing: bool = False) -> str:
    slot = state.get("current_slot") or {}
    cross = slot.get("cross_questions") or []
    follow = None
    if state.get("deepen_same_subtopic"):
        follow = (
            "Candidate answered well. Ask a harder, more specific follow-up "
            "within this same subtopic (do not switch topics)."
        )
    elif cross:
        idx = min(state.get("cross_index", 0), len(cross) - 1)
        follow = cross[idx]

    prompt = get_sde_system_prompt(
        difficulty=state["difficulty"],
        candidate_name=state["candidate_name"],
        topic=slot.get("topic_display", ""),
        subtopic=slot.get("subtopic_name", ""),
        seed_question=slot.get("seed_question", ""),
        follow_up_hint=follow,
        weights=state.get("weight_config"),
    )

    if closing:
        prompt += get_closing_system_addendum(state["candidate_name"])

    return prompt


def start_session(
    candidate_name: str,
    difficulty: Difficulty = "medium",
    projects_weight: int = 25,
    dsa_weight: int = 25,
    core_cs_weight: int = 25,
    subjectivity_weight: int = 25,
    core_cs_topics: list[str] | None = None,
    resume_data: dict | None = None,
    max_questions: int = 20,
    session_id: str | None = None,
) -> dict[str, Any]:

    sid = session_id or str(uuid.uuid4())
    if core_cs_topics is None:
        core_cs_topics = ["OS", "OOPS", "DBMS", "System Design"]

    topic_weights = build_topic_weights(
        projects_weight,
        dsa_weight,
        core_cs_weight,
        subjectivity_weight,
        core_cs_topics,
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
            "subjectivity": subjectivity_weight,
        },
        "core_cs_topics": core_cs_topics,
        "topic_weights": topic_weights,
        "current_slot": None,
        "cross_index": 0,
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
    opening = _opening_message(candidate_name, slot)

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
    system_prompt = _build_system_prompt(state, closing=closing)
    reply = _call_llm(system_prompt, state["conversation"])
    clean_reply = re.sub(r"\[INTERNAL:.*?\]", "", reply).strip()
    state.pop("deepen_same_subtopic", None)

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
