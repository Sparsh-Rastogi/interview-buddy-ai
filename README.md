# 🤖 Interview Buddy AI

> An intelligent mock interview agent that simulates realistic technical and domain-specific interviews, adapts to your resume, and gives you a personalized roadmap to improve.

---

## 📌 Project Submission

This is a group project submitted as part of the **Exploratory Project** for **EC-291** at **Electronics Department**.

| Team Member | Roll Number |
|---|---|
| Labhshetwar Soham Laxmikant | 24095052 |
| Nisha | 24095071 |
| Sparsh Rastogi | 24095113 |

---

## 🧠 What is Interview Buddy AI?

Interview Buddy AI is a full-stack AI-powered mock interview platform. A user uploads their resume, selects their target role, and the system conducts a structured, adaptive interview — asking relevant questions, cross-examining vague answers, tracking performance, and finally generating a detailed evaluation report and a personalized weekly study roadmap, both of which can be downloaded as PDFs.

The AI interviewer persona (**Aria**) behaves like a real interviewer: it does not give away answers, challenges shallow responses with follow-up questions, adjusts difficulty dynamically, and covers all topics relevant to the user's target role.

---

## 🗂️ Project Structure

```
Interview-Buddy-AI/
├── backend/
│   ├── app/
│   │   ├── ai/                   # Core AI engine
│   │   │   ├── Interviewer.py    # General adaptive interview engine
│   │   │   ├── SdeInterviewer.py # Specialized SDE interview engine
│   │   │   ├── Evaluator.py      # Post-session evaluation engine
│   │   │   ├── Roadmap.py        # Personalized roadmap generator
│   │   │   ├── Resume_parser.py  # PDF/DOCX resume parser
│   │   │   ├── prompts.py        # All system prompt factories
│   │   │   ├── topic_bank.py     # JSON-backed question bank manager
│   │   │   └── topic_loader.py   # Topic file utilities
│   │   ├── routes/               # FastAPI route handlers
│   │   │   ├── upload.py         # Resume upload & parsing
│   │   │   ├── start.py          # Session initialization
│   │   │   ├── answer.py         # Answer submission (general mode)
│   │   │   ├── sde_interview.py  # SDE-specific interview routes
│   │   │   ├── evaluate.py       # Evaluation endpoint
│   │   │   └── roadmap.py        # Roadmap generation endpoint
│   │   ├── db/                   # SQLAlchemy models & DB setup
│   │   │   ├── db.py             # Engine & Base setup
│   │   │   ├── models.py         # Session & Evaluation ORM models
│   │   │   └── schemas.py        # Pydantic response schemas
│   │   ├── utils/
│   │   │   └── redis_client.py   # Redis session persistence helpers
│   │   ├── config.py             # Settings (env vars, upload dir, Redis URL)
│   │   └── main.py               # FastAPI app entry point
│   ├── Topics/
│   │   └── questions/            # JSON question banks (DSA, OS, DBMS, OOPS, System Design)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/                # React page components
│   │   │   ├── Landing.tsx       # Home page
│   │   │   ├── Onboarding.tsx    # General interview setup (resume upload, role)
│   │   │   ├── SdeOnboarding.tsx # SDE-specific interview configuration
│   │   │   ├── Interview.tsx     # General interview chat interface
│   │   │   ├── SdeInterview.tsx  # SDE interview chat interface
│   │   │   ├── Results.tsx       # Evaluation results display
│   │   │   └── Roadmap.tsx       # Study roadmap display
│   │   ├── store/
│   │   │   └── interviewStore.ts # Zustand global state (session, messages, eval)
│   │   ├── api/                  # Axios API client functions
│   │   ├── components/           # Reusable UI components (shadcn/ui)
│   │   ├── hooks/                # Custom React hooks
│   │   ├── types/                # TypeScript type definitions
│   │   └── utils/                # Utility functions
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

---

## ⚙️ Tech Stack

| Layer | Technology | Details |
|---|---|---|
| **Frontend Framework** | React 18 + TypeScript | Vite build tool, SWC compiler |
| **UI Components** | shadcn/ui + Radix UI | Accessible, headless component primitives |
| **Styling** | Tailwind CSS v3 | Utility-first CSS with `tailwindcss-animate` |
| **State Management** | Zustand | Lightweight global store for session & interview state |
| **HTTP Client** | Axios | Centralized API client for all backend calls |
| **Data Fetching** | TanStack Query v5 | Server state caching and async management |
| **Routing** | React Router DOM v6 | Client-side navigation between pages |
| **PDF Export** | html2pdf.js | Client-side DOM-to-PDF rendering |
| **Speech Input** | Web Speech API | `webkitSpeechRecognition` for voice-to-text |
| **Charts** | Recharts | Score visualization in evaluation results |
| **Backend Framework** | FastAPI (Python) | Async REST API with auto-generated OpenAPI docs |
| **AI / LLM** | Groq API | `openai/gpt-oss-120b` as primary model; exponential backoff retries |
| **Semantic Scoring** | `sentence-transformers` | `all-MiniLM-L6-v2` for cosine similarity scoring of answers |
| **Resume Parsing** | pdfplumber + python-docx | Text extraction from PDF, DOCX, and TXT files |
| **Session Storage** | Redis | Ephemeral key-value store for live session state (1-hour TTL) |
| **Relational DB** | PostgreSQL + SQLAlchemy | Persistent storage for sessions and evaluation results |
| **Validation** | Pydantic v2 | Request/response schema validation in FastAPI |
| **Testing** | Vitest + Playwright | Unit tests and end-to-end browser tests |

---

## 🎯 Use Case

Targeted at:
- **CS/Engineering students** preparing for campus placements or internships
- **Job seekers** preparing for technical roles across Software, ML, Electronics, and Systems domains
- **Self-learners** who want honest, structured feedback on their technical knowledge

---

## 🎭 Interview Modes & Roles

Interview Buddy AI supports two distinct interview engines:

### 1. General Interview Mode
A sequential domain-based interview that rotates through all topic areas. Suited for ML, Electronics, and System Design roles.

| Role | Domains Covered |
|---|---|
| **Software Engineer** | DSA, OOP, OS, DBMS, CN, Behavioral |
| **ML Engineer** | ML, DSA, OOP, Behavioral |
| **System Design** | OOP, OS, DBMS, CN, Behavioral |
| **Digital Electronics** | Digital Logic, VLSI, Signals, Behavioral |
| **Analog Electronics** | Analog Circuits, Signals, Behavioral |

### 2. SDE Interview Mode (Specialized)
A weighted-topic interview engine designed specifically for Software Development Engineer roles. It distributes questions probabilistically across three buckets — **Projects**, **DSA**, and **Core CS** — using configurable weight percentages.

| Configurable Parameter | Default |
|---|---|
| Projects weight | 34% |
| DSA weight | 33% |
| Core CS weight | 33% (split across OS, OOPS, DBMS, System Design) |
| Question style distribution | 50% objective / 25% subjective / 25% elaborative |
| Number of questions | 12 (configurable up to 50) |

---

## 🏗️ Architecture & Data Flow

```
User Browser
    │
    ├── Upload Resume (PDF/DOCX)
    │       └──► POST /api/resume/upload
    │               ├── pdfplumber / python-docx extracts raw text
    │               ├── Groq LLM parses text → structured JSON
    │               │   (candidate_name, skills, projects, domain_exposure,
    │               │    weak_areas, strong_areas, resume_summary)
    │               └── Session saved to Redis (session_id as key)
    │
    ├── Start Interview
    │       └──► POST /api/interview/start  OR  POST /api/sde-interview/start
    │               ├── Reads session from Redis
    │               ├── Builds AI state object (domains, difficulty, scores[])
    │               ├── Generates opening question via Groq
    │               └── Updates Redis session with ai_state
    │
    ├── Submit Answer (repeated per turn)
    │       └──► POST /api/interview/answer  OR  POST /api/sde-interview/answer
    │               ├── Appends candidate answer to conversation history
    │               ├── Scores answer (heuristic + LLM rubric — see Scoring below)
    │               ├── Adjusts difficulty (easy → medium → hard)
    │               ├── Selects next topic/subtopic
    │               ├── Calls Groq with full conversation history + system prompt
    │               ├── Detects end-signal in LLM reply
    │               └── Persists updated state back to Redis
    │
    ├── Get Evaluation
    │       └──► GET /api/evaluation/{session_id}
    │               ├── Builds full conversation transcript
    │               ├── Sends transcript to Groq with evaluation prompt
    │               ├── Extracts structured JSON scores
    │               ├── Applies weighted scoring formula
    │               └── Returns grade, hire recommendation, feedback
    │
    └── Get Roadmap
            └──► GET /api/roadmap/{session_id}
                    ├── Reads evaluation result (grade, weak_areas)
                    ├── Determines roadmap length by grade (A+: 4 wks → F: 12 wks)
                    ├── Determines weekly hours by grade (A+: 5 hrs → F: 25 hrs)
                    ├── Sends to Groq with roadmap prompt
                    └── Returns week-by-week structured JSON plan
```

---

## 🧠 AI Engine Deep Dive

### AI Persona: Aria
The AI interviewer is named **Aria**, defined by a fixed `_PERSONA` system prompt embedded at the start of every Groq call. Aria's behavioral rules are injected into every turn:
- Ask exactly **one question per turn**
- Never reveal answers
- Cross-examine weak answers
- Stay within 120 words per response
- No markdown in output

### Scoring System (Hybrid Semantic + LLM Rubric)
Each candidate answer is scored on a **0–10 scale** using a two-stage process:

1. **Semantic Similarity (60% weight)**
   - The expected ideal answer for that question is generated via Groq and cached in-memory (`_EXPECTED_CACHE`)
   - Both the candidate's answer and the ideal answer are embedded using `sentence-transformers` (`all-MiniLM-L6-v2`)
   - Cosine similarity is computed and mapped to a 0–10 score using a piecewise linear scale

2. **LLM Rubric Score (40% weight)**
   - Groq is asked to evaluate the answer directly on correctness, completeness, reasoning, and edge cases
   - Returns a single integer score

3. **Final score** = `0.6 × semantic_score + 0.4 × llm_rubric_score`

### Adaptive Difficulty
- Score ≥ 7 → `consecutive_correct` counter incremented
- Score ≤ 3 → `consecutive_wrong` counter incremented
- After **2 consecutive correct** → difficulty steps up (`easy → medium → hard`)
- After **2 consecutive wrong** → difficulty steps down
- Counters reset on each threshold crossing

### Domain Rotation
- **General mode**: 5 questions per domain (`_QUESTIONS_PER_DOMAIN = 5`), then advances to the next domain
- **SDE mode**: Topics are selected probabilistically by weight. After 3 questions on the same subtopic (`_SUBTOPIC_ROTATE_AFTER = 3`), a new topic slot is assigned. Within a slot, the LLM generates either a "deepen" (score ≥ 7) or "probe" (score < 7) follow-up

### Resume-Aware Domain Ordering
When a resume is provided, domains are reordered based on keywords found in the resume summary:
- ML/deep learning keywords → `ML` prioritized first
- Backend/API/system design keywords → `System Design` prioritized
- DSA/algorithms/C++ keywords → `DSA` prioritized

The first 2 questions are always drawn from resume content.

### SDE Topic Bank (`topic_bank.py`)
Structured JSON files under `backend/Topics/questions/` store curated question cues organized by:
- **Question style**: `objective` (factual), `subjective` (open-ended reasoning), `elaborative` (deep-dive design)
- **Difficulty level**: `easy`, `medium`, `hard`

A cue (a short hint/context string) is randomly selected from the bank and injected into the system prompt as a seed — the LLM then paraphrases it to generate an actual question. This prevents verbatim repetition while maintaining topic focus.

### Session Termination
The AI detects the end of the interview by looking for the phrase **"that wraps up our session for today"** in the LLM's reply (`_END_SIGNAL`). When `closing=True` (triggered near `max_questions - 2`), a closing addendum is appended to the system prompt instructing Aria to end in 2 turns with that exact phrase.

---

## 📊 Evaluation Engine

The evaluator (`Evaluator.py`) processes the full conversation transcript and produces a structured JSON report.

### Score Dimensions & Weights

| Dimension | Weight |
|---|---|
| Technical Knowledge | 30% |
| Problem Solving | 25% |
| Depth of Understanding | 20% |
| Communication | 15% |
| Code Quality | 5% |
| Behavioral Competency | 5% |

**Overall score** = weighted sum across all dimensions, with a 15% smoothing blend toward the arithmetic mean.

### Grade & Hire Recommendation

| Score | Grade | Hire Decision |
|---|---|---|
| ≥ 9.0 | A+ | Strong Hire |
| ≥ 8.0 | A | Strong Hire |
| ≥ 7.0 | B+ | Hire |
| ≥ 6.0 | B | Hire |
| ≥ 5.5 | C | Borderline |
| ≥ 4.0 | D | No Hire |
| < 4.0 | F | No Hire |

---

## 🗺️ Roadmap Generator

The roadmap (`Roadmap.py`) is personalized to the candidate's **grade** and **weak areas**:

| Grade | Roadmap Length | Weekly Hours |
|---|---|---|
| A+ / A | 4 weeks | 5 / 8 hrs |
| B+ / B | 6 / 8 weeks | 10 / 12 hrs |
| C | 10 weeks | 15 hrs |
| D / F | 12 weeks | 20 / 25 hrs |

Weak areas are sorted by ascending domain score (worst-first priority). Only domains **relevant to the target role** are included in the roadmap (e.g., DSA is not in an Analog Electronics roadmap).

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/resume/upload` | Upload resume (PDF/DOCX/TXT), parse, create Redis session |
| `POST` | `/api/interview/start` | Start general interview session |
| `POST` | `/api/interview/answer` | Submit answer, get next question (general mode) |
| `POST` | `/api/interview/end` | Manually end general interview session |
| `POST` | `/api/sde-interview/start` | Start SDE-mode interview with weighted topics |
| `POST` | `/api/sde-interview/answer` | Submit answer, get next question (SDE mode) |
| `GET` | `/api/sde-interview/topics` | List all available SDE topic keys |
| `GET` | `/api/evaluation/{session_id}` | Generate and return evaluation report |
| `GET` | `/api/roadmap/{session_id}` | Generate and return personalized study roadmap |

FastAPI auto-generated interactive docs: `http://localhost:8000/docs`

---

## 🗄️ Session State Schema (Redis)

Each session is stored in Redis as a JSON blob under the `session_id` key (1-hour TTL). Key fields:

```json
{
  "session_id": "uuid",
  "parsed_resume": { "candidate_name": "...", "skills": {}, "projects": [], "resume_summary": "..." },
  "ai_state": {
    "mode": "sde | general",
    "difficulty": "easy | medium | hard",
    "conversation": [{ "role": "model | user", "content": "..." }],
    "questions_asked": ["..."],
    "domain_scores": { "DSA": [7, 8], "OS": [4] },
    "consecutive_correct": 0,
    "consecutive_wrong": 0,
    "status": "active | ended",
    "question_count": 5,
    "max_questions": 12
  },
  "interview_mode": "sde | general",
  "is_done": false
}
```

---

## 🚀 Getting Started

Refer to the individual README files for full setup:

- **Backend:** `backend/README.md` — FastAPI server setup, Python dependencies, `.env` configuration
- **Frontend:** `frontend/README.md` — React app setup, Axios configuration, environment variables

**Quick start (after following both READMEs):**

```bash
# Terminal 1 — Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2 — Frontend
cd frontend
npm run dev
```

### Environment Variables

**Backend (`.env`)**:
```
GROQ_API_KEY=your_groq_api_key
REDIS_URL=redis://localhost:6379
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
UPLOAD_DIR=uploads/
```

**Frontend (`frontend/.env`)**:
```
VITE_API_URL=http://localhost:8000
```

### Prerequisites
- Python 3.10+
- Node.js 18+ (or Bun)
- Redis server running locally
- PostgreSQL instance

---

## 📄 PDF Downloads

Users can download two documents at the end of every interview session:

- **Interview Summary PDF** — full transcript with questions, answers, scores, and feedback
- **Study Roadmap PDF** — personalized week-by-week improvement plan

Both are generated client-side using **html2pdf.js**, which renders the on-screen React component directly into a downloadable PDF — no server round-trip required for export.

---

## 🔮 Future Enhancements

### 🏢 Company-Specific Interview Modes
Specialized prompting per company (e.g., Google, Amazon, Nvidia, Qualcomm) to simulate the style, difficulty, and focus areas of that company's actual interview process.

### 🧩 LeetCode Problem Integration
After identifying a weak DSA topic, the system would surface specific LeetCode (or similar) problems tagged to that topic — giving the user a direct, actionable next step.

### 📊 Performance History & Analytics
Track interview performance over multiple sessions. Show improvement trends across domains, topics, and difficulty levels through a personal dashboard.

### 🎤 Full Voice Mode
Two-way voice: TTS output from Aria + voice input from the candidate, enabling a completely hands-free interview experience.

---

## 📝 Notes

- All API keys (Groq, etc.) are stored in `.env` files and are **never committed** to the repository.
- Session state is stored in **Redis** with a 1-hour TTL and auto-expires after the session ends.
- Evaluation and roadmap results are also persisted to **PostgreSQL** via SQLAlchemy ORM.
- Voice input via `webkitSpeechRecognition` works best on Chromium-based browsers (Chrome, Edge). Firefox support is limited.
- The Groq client uses **exponential backoff** retry logic (up to 3 attempts, sleeping `2^attempt` seconds between retries) before falling back to the secondary model.
- The semantic scoring cache (`_EXPECTED_CACHE`) is in-memory and **not shared across workers**. For multi-worker deployments, this cache should be moved to Redis.

---

## 📚 What We Learnt

### Technical

**Prompt Engineering**
Working with the Groq API taught us that the quality of the AI's output is almost entirely dependent on how well the system prompt is written. We learnt how to structure multi-role prompts, enforce behavioral constraints (no giving away answers, dynamic difficulty), and use conversation history to maintain context across a full interview session.

**Hybrid Scoring with Semantic Embeddings**
We combined two signals — cosine similarity using `sentence-transformers` and LLM rubric scoring — to build a more robust evaluation than either approach alone. This taught us about vector embeddings, similarity metrics, and the limitations of pure LLM-based evaluation (inconsistency, hallucination).

**Redis for Session Management**
We used Redis for the first time to manage live session state — storing per-session conversation history, asked questions, and user performance signals. This taught us the difference between ephemeral in-memory state and a proper key-value store, and how TTL (time-to-live) can automatically clean up stale sessions.

**FastAPI & RESTful API Design**
Building the backend in FastAPI gave us hands-on experience designing a clean REST API — choosing the right HTTP methods, writing Pydantic schemas for request/response validation, and understanding how async route handlers work in Python.

**Resume Parsing**
Extracting structured information from unformatted PDF and DOCX resumes is harder than it looks. We learnt how to use `pdfplumber` and `python-docx` to extract raw text, then use the LLM itself to parse that text into structured fields like skills, projects, and domains.

**Frontend State Architecture with Zustand**
Managing a multi-step interview flow — resume upload → onboarding → live interview → evaluation → roadmap — required careful state design. We used Zustand to hold the global session state (session ID, messages, evaluation results, roadmap weeks) and kept component state local where possible.

**Client-Side PDF Generation with html2pdf.js**
Rather than generating PDFs server-side, we used html2pdf.js to convert rendered React components directly into downloadable PDFs. This taught us about DOM-to-canvas rendering, page-break handling, and the trade-offs between client-side and server-side PDF generation.

---

### Team & Project Management

**Defining Interfaces Before Writing Code**
The most valuable process decision we made was agreeing on the API contract (request/response shapes in `schemas.py`) before anyone wrote a single route or Axios call. This meant all three members could work in parallel without blocking each other.

**Modular Ownership**
Splitting the project into three distinct layers — AI core, backend API, and frontend integration — with clear file-level ownership made it easy to track progress and avoid merge conflicts. Each member had a visible, testable deliverable at every stage.

**Debugging Across Three Layers**
When something broke, it could be the prompt, the route, or the frontend. We learnt to isolate each layer independently — using FastAPI's `/docs` to test routes without the frontend, and using hardcoded mock responses in Axios before the backend was ready.

**Scope Management**
We started with a broader feature list and had to make deliberate decisions about what to cut for the submission deadline. Prioritising core functionality (adaptive interview, evaluation, PDF export) over nice-to-haves (leaderboard, HR round) was a valuable lesson in scoping a project realistically.

---

## 📃 License

This project was developed for academic purposes as part of an exploratory project submission. Not intended for commercial use.