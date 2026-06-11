"""
Topic banks: backend/Topics/questions/*.json (v2 schema).
Picks topic by weight → question style by probability → cue by difficulty.
Projects use resume data (no JSON).
"""

from __future__ import annotations

import json
import os
import random
from typing import Any, Literal

Difficulty = Literal["easy", "medium", "hard"]
QuestionStyle = Literal["objective", "subjective", "elaborative"]

TOPICS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../Topics/questions")
)

CORE_TOPIC_FILES = {
    "OS": "OS",
    "OOPS": "OOPS",
    "DBMS": "DBMS",
    "System Design": "System_Design",
}

JSON_TOPIC_KEYS = {
    "DSA": "DSA",
    **CORE_TOPIC_FILES,
}

DEFAULT_STYLE_WEIGHTS = {"objective": 50, "subjective": 25, "elaborative": 25}
STYLES: tuple[QuestionStyle, ...] = ("objective", "subjective", "elaborative")

_bank_cache: dict[str, dict[str, Any]] = {}


def _load_bank(topic_key: str) -> dict[str, Any]:
    if topic_key in _bank_cache:
        return _bank_cache[topic_key]

    filename = JSON_TOPIC_KEYS.get(topic_key)
    if not filename:
        raise ValueError(f"No JSON bank for topic: {topic_key}")

    path = os.path.join(TOPICS_DIR, f"{filename}.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    _bank_cache[topic_key] = data
    return data


def _normalize_style_weights(weights: dict[str, int] | None) -> dict[str, float]:
    w = weights or DEFAULT_STYLE_WEIGHTS
    o = max(float(w.get("objective", 50)), 0)
    s = max(float(w.get("subjective", 25)), 0)
    e = max(float(w.get("elaborative", 25)), 0)
    total = o + s + e
    if total <= 0:
        return {"objective": 0.5, "subjective": 0.25, "elaborative": 0.25}
    return {"objective": o / total, "subjective": s / total, "elaborative": e / total}


def pick_question_style(
    topic_key: str,
    default_style_weights: dict[str, int] | None,
    per_topic_style_weights: dict[str, dict[str, int]] | None,
) -> QuestionStyle:
    override = (per_topic_style_weights or {}).get(topic_key)
    normed = _normalize_style_weights(override or default_style_weights)
    return random.choices(
        list(STYLES),
        weights=[normed["objective"], normed["subjective"], normed["elaborative"]],
        k=1,
    )[0]


def _resolve_difficulty(style: QuestionStyle, difficulty: Difficulty) -> Difficulty:
    if style == "elaborative" and difficulty == "easy":
        return "medium"
    return difficulty


def _pick_cue_from_section(section: dict[str, list[str]], difficulty: Difficulty) -> str | None:
    cues = section.get(difficulty)
    if cues:
        return random.choice(cues)
    for fallback in (difficulty, "medium", "easy", "hard"):
        cues = section.get(fallback)
        if cues:
            return random.choice(cues)
    return None


def _cue_label(cue: str) -> str:
    clean = cue.strip()
    if len(clean) <= 48:
        return clean
    return clean[:45].rstrip() + "…"


def _resume_text(resume_data: dict | None) -> str:
    if not resume_data:
        return "No resume parsed — ask about a recent project they describe."
    for key in ("resume_summary", "summary", "raw_text"):
        val = resume_data.get(key)
        if val and isinstance(val, str):
            return val[:2000]
    parts = []
    for key in ("skills", "experience", "projects", "education"):
        val = resume_data.get(key)
        if val:
            parts.append(f"{key}: {val}")
    return "\n".join(parts)[:2000] if parts else str(resume_data)[:2000]


def build_topic_weights(
    projects: int,
    dsa: int,
    core_cs: int,
    core_cs_topics: list[str],
) -> dict[str, float]:
    weights: dict[str, float] = {}
    if projects > 0:
        weights["Projects"] = float(projects)
    if dsa > 0:
        weights["DSA"] = float(dsa)
    enabled = [t for t in core_cs_topics if t in CORE_TOPIC_FILES]
    if core_cs > 0 and enabled:
        share = float(core_cs) / len(enabled)
        for t in enabled:
            weights[t] = share
    return weights


def pick_topic_key(weights: dict[str, float], exclude: str | None = None) -> str:
    keys = [k for k in weights if weights[k] > 0 and k != exclude]
    if not keys:
        keys = [k for k in weights if weights[k] > 0]
    if not keys:
        return "DSA"
    vals = [weights[k] for k in keys]
    return random.choices(keys, weights=vals, k=1)[0]


def pick_interview_slot(
    topic_key: str,
    difficulty: Difficulty,
    resume_data: dict | None = None,
    default_style_weights: dict[str, int] | None = None,
    per_topic_style_weights: dict[str, dict[str, int]] | None = None,
) -> dict[str, Any]:
    style = pick_question_style(topic_key, default_style_weights, per_topic_style_weights)
    resolved_diff = _resolve_difficulty(style, difficulty)

    if topic_key == "Projects":
        resume_text = _resume_text(resume_data)
        style_prompts = {
            "objective": "Ask factual questions about technologies, role, and scope from their resume.",
            "subjective": "Ask about trade-offs, decisions, and reasoning behind their project choices.",
            "elaborative": "Ask them to walk through architecture, design, and lessons learned in depth.",
        }
        cue = f"{style_prompts[style]} Resume context:\n{resume_text}"
        return {
            "topic_key": "Projects",
            "topic_display": "Projects & Experience",
            "subtopic_name": "Resume projects",
            "question_style": style,
            "difficulty": resolved_diff,
            "seed_cue": cue,
            "usage_note": "Frame questions from resume — never read resume text verbatim.",
        }

    bank = _load_bank(topic_key)
    section = bank.get(style) or {}
    cue = _pick_cue_from_section(section, resolved_diff)
    if not cue:
        cue = f"Explore {bank.get('topic', topic_key)} at {resolved_diff} level ({style})."

    return {
        "topic_key": topic_key,
        "topic_display": bank.get("topic", topic_key),
        "subtopic_name": _cue_label(cue),
        "question_style": style,
        "difficulty": resolved_diff,
        "seed_cue": cue,
        "usage_note": bank.get(
            "usage_note",
            "Use the cue as context — paraphrase dynamically; do not read verbatim.",
        ),
    }


def list_available_topics() -> list[str]:
    return ["Projects", "DSA", *CORE_TOPIC_FILES.keys()]
