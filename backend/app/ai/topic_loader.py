"""Backward-compatible re-exports — use topic_bank.py."""

from app.ai.topic_bank import (  # noqa: F401
    build_topic_weights,
    list_available_topics,
    pick_interview_slot,
    pick_topic_key,
)

pick_subtopic_and_question = pick_interview_slot
