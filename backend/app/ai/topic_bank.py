"""
Load topic question banks from backend/Topics/questions/*.json
and pick weighted topic → subtopic → seed question.
"""

from __future__ import annotations

import json
import os
import random
from typing import Any

TOPICS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../Topics/questions")
)

# UI label → JSON filename stem
CORE_TOPIC_FILES = {
    "OS": "OS",
    "OOPS": "OOPS",
    "DBMS": "DBMS",
    "System Design": "System_Design",
}

TOPIC_FILE_MAP = {
    "Projects": "Projects",
    "DSA": "DSA",
    "Subjectivity": "Subjectivity",
    **CORE_TOPIC_FILES,
}

_bank_cache: dict[str, dict[str, Any]] = {}


def _load_bank(topic_key: str) -> dict[str, Any]:
    if topic_key in _bank_cache:
        return _bank_cache[topic_key]

    filename = TOPIC_FILE_MAP.get(topic_key)
    if not filename:
        raise ValueError(f"Unknown topic key: {topic_key}")

    path = os.path.join(TOPICS_DIR, f"{filename}.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    _bank_cache[topic_key] = data
    return data


def build_topic_weights(
    projects: int,
    dsa: int,
    core_cs: int,
    subjectivity: int,
    core_cs_topics: list[str],
) -> dict[str, float]:
    """Map topic keys to non-negative weights from user sliders."""
    weights: dict[str, float] = {}

    if projects > 0:
        weights["Projects"] = float(projects)
    if dsa > 0:
        weights["DSA"] = float(dsa)
    if subjectivity > 0:
        weights["Subjectivity"] = float(subjectivity)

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


def pick_subtopic_and_question(topic_key: str) -> dict[str, Any]:
    bank = _load_bank(topic_key)
    subtopics = bank.get("subtopics") or []
    if not subtopics:
        raise ValueError(f"No subtopics in bank for {topic_key}")

    sub = random.choice(subtopics)
    questions = sub.get("questions") or []
    cross = sub.get("cross_questions") or []

    seed = random.choice(questions) if questions else f"Tell me about {sub.get('name', topic_key)}."

    return {
        "topic_key": topic_key,
        "topic_display": bank.get("display_name", topic_key),
        "subtopic_id": sub.get("id", ""),
        "subtopic_name": sub.get("name", ""),
        "seed_question": seed,
        "cross_questions": cross,
    }


def list_available_topics() -> list[str]:
    return list(TOPIC_FILE_MAP.keys())
