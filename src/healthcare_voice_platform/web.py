"""FastAPI web interface for the healthcare voice platform.

Provides:
  - Chat API endpoint (POST /chat) — uses OpenAI Agents SDK Runner
  - Streaming chat (POST /chat/stream) — uses Runner.run_streamed
  - Web UI dashboard with quick actions
"""

from __future__ import annotations

import asyncio
import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse

app = FastAPI(
    title="Healthcare Voice Platform",
    description="AI voice platform for healthcare operations",
    version="0.2.0",
)

_orchestrator = None


def _get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        from .settings import load_settings
        from .agents.orchestrator import Orchestrator

        if os.path.exists(".env"):
            load_dotenv()
        settings = load_settings()
        os.environ.setdefault("OPENAI_API_KEY", settings.openai_api_key)
        _orchestrator = Orchestrator(settings)
    return _orchestrator


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Healthcare Voice Platform</title>
<style>
  :root {
    --bg: #0f172a;
    --surface: #1e293b;
    --surface-2: #273548;
    --border: #334155;
    --primary: #3b82f6;
    --primary-hover: #2563eb;
    --success: #22c55e;
    --warning: #f59e0b;
    --danger: #ef4444;
    --text: #f1f5f9;
    --text-muted: #94a3b8;
    --radius: 12px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
  }
  .header {
    padding: 20px 32px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .header h1 { font-size: 20px; font-weight: 600; }
  .header .badge {
    background: var(--primary);
    color: white;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 100px;
    font-weight: 500;
  }
  .header .badge.green {
    background: var(--success);
  }
  .container {
    max-width: 900px;
    margin: 0 auto;
    padding: 24px;
  }
  .chat-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    height: 500px;
    overflow-y: auto;
    padding: 20px;
    margin-bottom: 16px;
  }
  .msg {
    margin-bottom: 16px;
    max-width: 85%;
    padding: 12px 16px;
    border-radius: var(--radius);
    line-height: 1.6;
    font-size: 14px;
    white-space: pre-wrap;
    word-wrap: break-word;
  }
  .msg.user {
    background: var(--primary);
    margin-left: auto;
    border-bottom-right-radius: 4px;
  }
  .msg.assistant {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-bottom-left-radius: 4px;
  }
  .msg .label {
    font-size: 11px;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .msg.user .label { color: rgba(255,255,255,0.7); }
  .input-row {
    display: flex;
    gap: 8px;
  }
  .input-row input {
    flex: 1;
    padding: 12px 16px;
    border-radius: var(--radius);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-size: 14px;
    outline: none;
  }
  .input-row input:focus { border-color: var(--primary); }
  .input-row button {
    padding: 12px 24px;
    border-radius: var(--radius);
    border: none;
    background: var(--primary);
    color: white;
    font-weight: 600;
    cursor: pointer;
    font-size: 14px;
    transition: background 0.15s;
    white-space: nowrap;
  }
  .input-row button:hover { background: var(--primary-hover); }
  .input-row button:disabled { opacity: 0.5; cursor: not-allowed; }
  .quick-actions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 16px;
  }
  .quick-actions button {
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-muted);
    font-size: 12px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .quick-actions button:hover {
    border-color: var(--primary);
    color: var(--text);
  }
  .arch-note {
    margin-top: 24px;
    padding: 12px 16px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    font-size: 12px;
    color: var(--text-muted);
    line-height: 1.6;
  }
  .arch-note strong { color: var(--text); }
</style>
</head>
<body>
<div class="header">
  <h1>Healthcare Voice Platform</h1>
  <span class="badge">OpenAI Agents SDK</span>
  <span class="badge green">v0.2</span>
</div>
<div class="container">
  <div class="chat-box" id="chat"></div>
  <form class="input-row" id="form">
    <input type="text" id="input" placeholder="Ask about eligibility, claims, prior auth, pharmacy benefits, providers..." autocomplete="off" />
    <button type="submit" id="send">Send</button>
  </form>
  <div class="quick-actions">
    <button onclick="ask('Check eligibility for member ABC123456')">Check Eligibility</button>
    <button onclick="ask('What is the status of claim CLM-2025-002?')">Claim Status</button>
    <button onclick="ask('Does MRI lumbar spine require prior auth for UnitedHealthcare?')">Prior Auth Check</button>
    <button onclick="ask('Is Ozempic covered on formulary?')">Drug Formulary</button>
    <button onclick="ask('Find in-network cardiologists accepting new patients for Aetna')">Find Provider</button>
    <button onclick="ask('Look up CPT code 99214')">CPT Lookup</button>
  </div>
  <div class="arch-note">
    <strong>Architecture:</strong> Triage Agent routes to specialized agents (Eligibility, Claims, Prior Auth, Pharmacy, Provider, Coding) via handoffs.
    Powered by OpenAI Agents SDK with function tools. Voice mode uses the Realtime API.
  </div>
</div>
<script>
const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');
const sendBtn = document.getElementById('send');

function addMsg(role, text) {
  const d = document.createElement('div');
  d.className = 'msg ' + role;
  const label = document.createElement('div');
  label.className = 'label';
  label.textContent = role === 'user' ? 'You' : 'Assistant';
  d.appendChild(label);
  d.appendChild(document.createTextNode(text));
  chat.appendChild(d);
  chat.scrollTop = chat.scrollHeight;
}

async function send(text) {
  if (!text.trim()) return;
  addMsg('user', text);
  input.value = '';
  sendBtn.disabled = true;
  const loader = document.createElement('div');
  loader.className = 'msg assistant';
  loader.innerHTML = '<div class="label">Assistant</div>Thinking...';
  loader.style.opacity = '0.6';
  chat.appendChild(loader);
  chat.scrollTop = chat.scrollHeight;
  try {
    const resp = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/x-www-form-urlencoded'},
      body: new URLSearchParams({text}),
    });
    const data = await resp.json();
    loader.remove();
    addMsg('assistant', data.response || data.error || 'No response.');
  } catch(e) {
    loader.remove();
    addMsg('assistant', 'Error: ' + e.message);
  }
  sendBtn.disabled = false;
  input.focus();
}

form.addEventListener('submit', (e) => { e.preventDefault(); send(input.value); });
function ask(text) { input.value = text; send(text); }
</script>
</body>
</html>"""


@app.post("/chat")
async def chat(text: str = Form(...)) -> JSONResponse:
    """Process a text message through the healthcare agent system."""
    text = (text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text must not be empty")
    try:
        orch = _get_orchestrator()
        response = await orch.run_text_async(text)
        return JSONResponse({"response": response})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/eligibility")
async def eligibility(member_id: str = Form(...)) -> JSONResponse:
    """Quick eligibility check."""
    try:
        orch = _get_orchestrator()
        response = await orch.run_text_async(f"Check eligibility for member {member_id}")
        return JSONResponse({"response": response})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/claims/status")
async def claim_status(claim_id: str = Form(...)) -> JSONResponse:
    """Quick claim status check."""
    try:
        orch = _get_orchestrator()
        response = await orch.run_text_async(f"Check status of claim {claim_id}")
        return JSONResponse({"response": response})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


def run() -> None:
    import uvicorn
    if os.path.exists(".env"):
        load_dotenv()
    uvicorn.run(app, host="127.0.0.1", port=8000)
