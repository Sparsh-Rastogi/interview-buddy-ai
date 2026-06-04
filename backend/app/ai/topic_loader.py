"""
Load topic banks from app/topics/*.json and pick subtopics/questions by weight.
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any

TOPICS_DIR = Path(__file__).resolve().parent.parent / "topics"

# Maps UI / weight keys to JSON filenames (without extension)
TOPIC_FILE_MAP: dict[str, str] = {
    "Projects": "Projects",
    "DSA": "DSA",
    "OS": "OS",
    "OOPS": "OOPS",
    "DBMS": "DBMS",
    "System Design": "SystemDesign",
    "Subjectivity": "Subjectivity",
}

CORE_CS_KEYS = ("OS", "OOPS", "DBMS", "System Design")


def load_topic_bank(topic_key: str) -> dict[str, Any]:
    filename = TOPIC_FILE_MAP.get(topic_key)
    if not filename:
        raise ValueError(f"Unknown topic: {topic_key}")

    path = TOPICS_DIR / f"{filename}.json"
    if not path.exists():
        raise FileNotFoundError(f"Topic bank not found: {path}")

    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_weighted_pool(weights: dict[str, float], core_cs_topics: list[str]) -> list[tuple[str, float]]:
    """Expand category weights into per-topic weights for random selection."""
    pool: list[tuple[str, float]] = []

    projects = max(float(weights.get("projects", 0)), 0)
    dsa = max(float(weights.get("dsa", 0)), 0)
    core_cs = max(float(weights.get("core_cs", 0)), 0)
    subjectivity = max(float(weights.get("subjectivity", 0)), 0)

    if projects > 0:
        pool.append(("Projects", projects))
    if dsa > 0:
        pool.append(("DSA", dsa))
    if subjectivity > 0:
        pool.append(("Subjectivity", subjectivity))

    enabled_core = [t for t in core_cs_topics if t in CORE_CS_KEYS]
    if core_cs > 0 and enabled_core:
        share = core_cs / len(enabled_core)
        for topic in enabled_core:
            pool.append((topic, share))

    total = sum(w for _, w in pool)
    if total <= 0:
        pool = [("DSA", 1.0)]
    return pool


def pick_topic(weights: dict[str, float], core_cs_topics: list[str]) -> str:
    pool = build_weighted_pool(weights, core_cs_topics)
    topics, w = zip(*pool)
    return random.choices(list(topics), weights=list(w), k=1)[0]


def pick_subtopic_and_question(
    topic_key: str,
    used_subtopics: set[str] | None = None,
) -> dict[str, Any]:
    """Random subtopic + seed question; prefer unused subtopics when possible."""
    bank = load_topic_bank(topic_key)
    subtopics: dict[str, Any] = bank["subtopics"]
    names = list(subtopics.keys())

    if used_subtopics:
        fresh = [n for n in names if f"{topic_key}:{n}" not in used_subtopics]
        if fresh:
            names = fresh

    subtopic_name = random.choice(names)
    data = subtopics[subtopic_name]
    questions = data.get("questions") or []
    follow_ups = data.get("follow_ups") or []

    if not questions:
        raise ValueError(f"No questions for subtopic {subtopic_name} in {topic_key}")

    seed_question = random.choice(questions)
    follow_up = random.choice(follow_ups) if follow_ups else None

    return {
        "topic": topic_key,
        "subtopic": subtopic_name,
        "seed_question": seed_question,
        "follow_up_hint": follow_up,
        "all_questions": questions,
        "all_follow_ups": follow_ups,
    }
