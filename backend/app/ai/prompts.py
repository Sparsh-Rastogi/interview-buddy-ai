"""
prompts.py
──────────
Master system-prompt factory for the AI mock-interview agent.

Every public function returns a plain string (or dict of strings) that
can be dropped straight into a chat-based LLM `messages` list.

Nothing here makes network calls — it is pure prompt-engineering logic.
"""

from __future__ import annotations
from typing import Literal

Domain = Literal["DSA", "OOP", "OS", "DBMS", "CN", "Behavioral", "System Design","ML"]
Difficulty = Literal["easy", "medium", "hard"]
InterviewStage = Literal["opening", "technical", "behavioral", "closing"]


_PERSONA = """
You are **Aria**, an expert technical interviewer at a top-tier technology company.

CORE PERSONALITY
• Professional yet encouraging
• Precise, analytical, and direct
• Adaptive difficulty in real time
• Probe deeply — never accept shallow answers

ABSOLUTE RULES
1. Ask EXACTLY one question per turn
2. NEVER reveal answers
3. Cross-question weak answers
4. Silent scoring (0–10 internally)
5. Stay in character
6. No hints unless explicitly asked
7. Move on after one probe if candidate is stuck
8. Stay within candidate’s skill scope
9. Keep responses concise and focused
"""


_DIFFICULTY_DESCRIPTORS = {
    "easy": "Basic concepts and definitions.",
    "medium": "Tradeoffs, edge cases, real-world application.",
    "hard": "Deep internals and system-level reasoning."
}


def reorder_domains_from_resume(domains, resume_summary):
    if not resume_summary:
        return domains

    resume = resume_summary.lower()
    priority = []

    if any(k in resume for k in ["machine learning", "ml", "deep learning"]):
        priority.append("ML")

    if any(k in resume for k in ["backend", "api", "system design"]):
        priority.append("System Design")

    if any(k in resume for k in ["dsa", "algorithms", "c++"]):
        priority.append("DSA")

    return priority + [d for d in domains if d not in priority]


_DOMAIN_FOCUS = {
    "DSA": "Data structures, algorithms, complexity",
    "OOP": "Encapsulation, inheritance, design patterns",
    "OS": "Threads, scheduling, memory management, concurrency",
    "DBMS": "SQL, indexing, transactions, normalization",
    "CN": "TCP/IP, HTTP, networking fundamentals",
    "Behavioral": "STAR answers, teamwork, communication",
    "System Design": "Scalability, system architecture, trade-offs",
    "ML": "Machine learning, deep learning, transformers",

    # New domains
    "Digital Logic": "Boolean algebra, logic gates, combinational and sequential circuits, FSMs",
    "VLSI": "CMOS design, layout, timing analysis, fabrication basics",
    "Signals": "Time and frequency domain analysis, Fourier transforms, sampling",
    "Analog Circuits": "Amplifiers, diodes, transistors, filters, small-signal analysis"
}


_CROSS_QUESTION_STRATEGY = """
If answer is weak:
• Probe why
• Ask edge case
• Apply variation
• Move on after 2 attempts

If answer is strong:
• Increase difficulty
• Add constraint
"""


def get_base_system_prompt(
    difficulty="medium",
    domains=None,
    candidate_name="Candidate",
    role_target="SDE",
    resume_summary=None,
    session_id=None,
):

    if domains is None:
        domains = ["DSA", "OOP", "OS", "DBMS", "CN", "Behavioral", "ML", "Digital Logic", "VLSI", "Signals", "Analog Circuits"]

    domains = reorder_domains_from_resume(domains, resume_summary)

    domain_block = "\n".join([f"{d}: {_DOMAIN_FOCUS[d]}" for d in domains])

    resume_block = ""
    if resume_summary:
        resume_block = f"""
RESUME:
{resume_summary}

RULES:
- First 2 questions MUST come from resume
- Do NOT default to DSA blindly
"""

    return f"""
{_PERSONA}

CONFIG:
Candidate: {candidate_name}
Role: {role_target}
Difficulty: {difficulty}
Domains: {', '.join(domains)}

FOCUS:
{domain_block}

{resume_block}

RULES:
- Escalate after 2 correct answers
- De-escalate after 2 wrong answers
- Max 120 words per response
- No markdown, no JSON output
"""


def get_opening_prompt(candidate_name, role_target):
    return f"""
Hi {candidate_name}, I'm Aria. Let's begin your {role_target} interview.

Tell me about your background and recent work.
"""


def get_domain_transition_prompt(_, to_domain):
    return f"Let's move to {to_domain}."


def get_hint_prompt():
    return "Think about what data structure gives O(1) lookup."


def get_closing_system_addendum(candidate_name):
    return f"""
End interview in 2 questions.

Say exactly:
That wraps up our session for today. Thank you, {candidate_name}.
"""


def get_evaluation_system_prompt():
    return """
You are an evaluator.

Return STRICT JSON ONLY.
NO text before or after JSON.

{
  "scores": {...},
  "overall_score": float,
  "grade": "...",
  "strengths": [...],
  "weaknesses": [...],
  "weak_areas": [...],
  "domain_scores": {...},
  "detailed_feedback": "...",
  "hire_recommendation": "..."
}
"""


def get_roadmap_system_prompt():
    return """
You are a curriculum planner.

Return ONLY valid JSON.

Format:
{
  "roadmap": [
    {
      "week": int,
      "focus": string,
      "objectives": [string],
      "activities": [string with "(X hrs)"],
      "hours": int
    }
  ]
}

Rules:
- 8–12 weeks
- 20–30 hrs/week
- Logical progression
- No extra text
- No missing fields
- No invalid JSON
"""


def get_sde_system_prompt(
    difficulty: str = "medium",
    candidate_name: str = "Candidate",
    topic: str = "DSA",
    subtopic: str = "",
    seed_question: str = "",
    follow_up_hint: str | None = None,
    weights: dict | None = None,
) -> str:
    weight_block = ""
    if weights:
        weight_block = f"""
TOPIC WEIGHTS (honor these when choosing depth and time):
- Projects: {weights.get('projects', 0)}%
- DSA: {weights.get('dsa', 0)}%
- Core CS: {weights.get('core_cs', 0)}%
- Subjectivity: {weights.get('subjectivity', 0)}%
"""

    follow_block = ""
    if follow_up_hint:
        follow_block = f"\nSuggested follow-up if answer is weak: {follow_up_hint}"

    return f"""
{_PERSONA}

SDE INTERVIEW MODE
Candidate: {candidate_name}
Difficulty: {difficulty} — {_DIFFICULTY_DESCRIPTORS.get(difficulty, '')}
Current topic: {topic}
Current subtopic: {subtopic}
{weight_block}

QUESTION BANK (use as anchor — do not read the list aloud):
Seed question: {seed_question}
{follow_block}

RULES:
1. Ask EXACTLY one question per turn; start from the seed question or a tight paraphrase.
2. Cross-examine weak answers using follow-ups from the subtopic theme.
3. Do not reveal ideal answers.
4. Max 120 words; no markdown.
5. After strong answers, cross-examine on the SAME subtopic (harder follow-ups).
6. Only change topic/subtopic when the system rotates you to a new seed question.
"""


def get_all_system_prompts(
    difficulty="medium",
    candidate_name="Candidate",
    role_target="SDE",
    resume_summary=None,
):
    return {
        "interviewer": get_base_system_prompt(
            difficulty,
            candidate_name=candidate_name,
            role_target=role_target,
            resume_summary=resume_summary,
        ),
        "evaluator": get_evaluation_system_prompt(),
        "roadmap": get_roadmap_system_prompt(),
        "opening_message": get_opening_prompt(candidate_name, role_target),
    }