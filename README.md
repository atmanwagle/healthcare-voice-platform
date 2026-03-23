# Healthcare Voice Platform

The nation's largest AI voice platform for healthcare operations. Voice agents, browser agents, and an orchestration layer for navigating the fragmented U.S. healthcare system — payer portals, eligibility verification, claims workflows, prior authorization, pharmacy benefits, and provider directories.

Built on the **OpenAI Agents SDK** with Realtime API for sub-second voice, **browser-use** for AI-driven portal navigation, and a multi-agent architecture with handoffs.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                      Orchestrator                                │
│  Runner (text) / RealtimeRunner (voice) / browser-use (portals)  │
├──────────────────────────────────────────────────────────────────┤
│                    Triage Agent                                   │
│  Routes to specialist agents via handoffs                        │
├──────┬──────┬──────────┬──────────┬──────────┬──────────────────┤
│Elig. │Claims│Prior Auth│Pharmacy  │Provider  │Medical Coding    │
│Agent │Agent │Agent     │Agent     │Agent     │Agent             │
├──────┴──────┴──────────┴──────────┴──────────┴──────────────────┤
│                    Function Tools (@function_tool)                │
│  Eligibility │ Claims │ Prior Auth │ Pharmacy │ Provider │ Codes │
├──────────────────────────────────────────────────────────────────┤
│                    Browser Agent (browser-use)                    │
│  AI-driven portal navigation — no hardcoded selectors            │
└──────────────────────────────────────────────────────────────────┘
```

### Key Design Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Agent framework | **OpenAI Agents SDK** (`openai-agents`) | Native voice/realtime support, handoffs, guardrails, tracing. LangChain AgentExecutor is deprecated. |
| Voice pipeline | **OpenAI Realtime API** via `RealtimeRunner` | Sub-second speech-to-speech over WebSocket. Replaces 3-round-trip Whisper→GPT→TTS pipeline. |
| Multi-agent routing | **Handoffs** between specialist agents | Triage agent delegates to domain experts. Each specialist has focused tools and instructions. |
| Browser automation | **browser-use** library | AI-driven navigation with natural language tasks. No brittle CSS selectors. 79K+ GitHub stars. |
| Tool definitions | **`@function_tool`** decorator | OpenAI Agents SDK native. Automatic Pydantic schema generation. |

## Components

### Specialist Agents (with Handoffs)
- **Triage Agent** — Understands the user's intent and hands off to the right specialist
- **Eligibility Agent** — Insurance coverage, copays, deductibles, plan details
- **Claims Agent** — Claim status, denials, submissions, appeals
- **Prior Auth Agent** — Auth requirements, submissions, status tracking
- **Pharmacy Agent** — Formulary, drug tiers, step therapy, pharmacy finder
- **Provider Agent** — Provider search, network verification, NPI lookup
- **Coding Agent** — ICD-10, CPT, HCPCS code lookup and diagnosis mapping

### Voice Mode (Realtime API)
- Speech-to-speech over a single WebSocket connection
- **Semantic VAD** — automatic turn detection, no push-to-talk needed
- **Interruption handling** — user can cut the agent off mid-sentence
- Streaming audio output — first audio bytes arrive while still generating
- All specialist agents available as `RealtimeAgent` with handoffs

### Browser Agent (browser-use)
- AI-driven payer portal navigation via natural language tasks
- Vision-based page understanding (screenshots + LLM analysis)
- Eligibility checks, claim status, prior auth submission, EOB downloads
- No hardcoded selectors — adapts to any portal layout

## Quickstart

### 1. Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

For browser agent support:
```bash
pip install browser-use
playwright install chromium
```

### 2. Configure

```bash
cp env.example .env
# Edit .env and set OPENAI_API_KEY
```

### 3. Run

**Text mode** (no microphone needed):
```bash
hvp --mode text
```

**Voice mode** (Realtime API, sub-second latency):
```bash
hvp --mode voice
```

**Workflow mode** (multi-step automated workflows):
```bash
hvp --mode workflow
```

**Web UI**:
```bash
hvp-web
# Open http://127.0.0.1:8000
```

## Usage Examples

### Eligibility Check
```
You: Check eligibility for member ABC123456
  [Eligibility Specialist]
Assistant: Eligibility check for date of service 2026-03-18
——————————————————————————————————————————————————
Member: Jane Doe (ABC123456)
Payer: Aetna
Plan: Aetna Choice POS II | Group: GRP-88210
Status: ACTIVE
Copay: $30 primary / $50 specialist
Deductible: $1500 ($820 met, $680 remaining)
Out-of-pocket max: $6000 ($4660 remaining)
```

### Denied Claim Resolution
```
You: What happened to claim CLM-2025-002?
  [Claims Specialist]
Assistant: Claim CLM-2025-002 was denied.
Denial reason: Prior authorization required (CO-197).
Next step: Obtain prior auth for CPT 72148 and resubmit.

You: What does that prior auth require?
  [Prior Authorization Specialist]
Assistant: CPT 72148 (MRI lumbar spine) requires prior auth from
UnitedHealthcare. You'll need: office visit notes, PT notes, and
prior imaging. Typical turnaround: 3-5 business days.
```

### Voice Mode
```
=== Healthcare Voice Platform (Voice Mode) ===
Using OpenAI Realtime API — just start speaking.
The agent uses semantic voice activity detection.
Press Ctrl+C to quit.

Listening...
  You: Is Ozempic covered on the formulary?
  [Pharmacy Specialist]
  Assistant: Ozempic is on formulary as Tier 3, Non-Preferred Brand.
  Copay is $150 for 30-day supply. Prior auth is required, and step
  therapy applies — the patient must trial metformin for 90 days first.
```

## Pre-Built Workflows

### Denial Resolution
1. Check claim status and identify denial reason
2. Look up prior auth requirements for the denied procedure
3. Summarize findings with step-by-step resolution plan

### New Patient Onboarding
1. Verify eligibility and benefits
2. Check pharmacy benefits
3. Find in-network providers accepting new patients
4. Produce onboarding summary

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Web UI dashboard |
| POST | `/chat` | Text chat with agent system |
| POST | `/eligibility` | Quick eligibility check |
| POST | `/claims/status` | Quick claim status check |

## Project Structure

```
healthcare-voice-platform/
├── pyproject.toml
├── env.example
├── README.md
└── src/
    └── healthcare_voice_platform/
        ├── __init__.py
        ├── settings.py          # Configuration (env vars, Realtime API settings)
        ├── errors.py            # Exception hierarchy
        ├── cli.py               # CLI (voice/text/workflow modes)
        ├── web.py               # FastAPI web UI + REST API
        ├── audio_io.py          # Audio I/O utilities (fallback)
        ├── stt.py / tts.py      # Legacy STT/TTS (fallback)
        ├── tts_stream.py        # Legacy streaming TTS (fallback)
        ├── tools/
        │   ├── eligibility.py   # @function_tool — insurance verification
        │   ├── claims.py        # @function_tool — claims management
        │   ├── prior_auth.py    # @function_tool — prior authorization
        │   ├── pharmacy.py      # @function_tool — pharmacy/formulary
        │   ├── provider.py      # @function_tool — provider directory
        │   ├── coding.py        # @function_tool — ICD-10, CPT, HCPCS
        │   └── web.py           # @function_tool — web search/fetch
        └── agents/
            ├── voice_agent.py   # Specialist agents + RealtimeAgent (handoffs)
            ├── browser_agent.py # browser-use AI portal navigation
            └── orchestrator.py  # Runner / RealtimeRunner / workflow engine
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Framework | **OpenAI Agents SDK** (`openai-agents` v0.12+) |
| Voice | **OpenAI Realtime API** via `RealtimeRunner` (WebSocket, semantic VAD) |
| LLM | GPT-4o-mini (text), GPT-4o-mini-realtime (voice) |
| Multi-Agent | Handoffs between specialized `Agent` / `RealtimeAgent` instances |
| Browser | **browser-use** (AI-driven, vision-based portal navigation) |
| Tools | `@function_tool` with automatic Pydantic schema generation |
| Web | FastAPI + Uvicorn |
| Audio | sounddevice + numpy (voice mode mic/speaker I/O) |

## Extending

### Adding a New Specialist Agent
1. Add tools in `src/healthcare_voice_platform/tools/`
2. Create a new specialist agent in `voice_agent.py`
3. Add it to the triage agent's `handoffs` list
4. Add a matching `RealtimeAgent` for voice mode

### Connecting Real Payer APIs
The mock data in the tools layer is designed to be swapped for real API calls (EDI 270/271, clearinghouse REST, FHIR endpoints). Each tool function documents what production integration looks like.

### Adding Browser Portal Workflows
Use `browser-use`'s natural language task descriptions — just describe what you want the agent to do on the portal in plain English:

```python
result = await run_browser_task(
    "Log into the Aetna provider portal, navigate to prior auth, "
    "and submit a new request for member XYZ789012, CPT 72148",
    settings,
)
```

## License

MIT
