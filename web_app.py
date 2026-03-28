from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from langchain_core.messages import HumanMessage
from dental_agent.agent import dental_graph
from pydantic import BaseModel
from typing import List

app = FastAPI(title="DentaBook — Dental Appointment System")


class MessageRequest(BaseModel):
    message: str


class MessageResponse(BaseModel):
    response: str


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DentaBook — Dental Appointments</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=Instrument+Sans:wght@300;400;500;600&display=swap" rel="stylesheet" />
  <style>
    /* ── Reset ── */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    /* ── Palette ── */
    :root {
      --bg:          #0A0F14;
      --surface:     #111820;
      --surface2:    #18222E;
      --border:      #1F2E3D;
      --mint:        #00D4AA;
      --mint-dim:    rgba(0,212,170,.12);
      --mint-glow:   rgba(0,212,170,.25);
      --gold:        #C9A85C;
      --text:        #D8E4EE;
      --muted:       #556677;
      --user-bg:     #163652;
      --user-border: #1F4E78;
      --sidebar-w:   300px;
    }

    /* ── Base ── */
    html, body { height: 100%; overflow: hidden; }
    body {
      font-family: 'Instrument Sans', sans-serif;
      background: var(--bg);
      color: var(--text);
      display: flex;
      flex-direction: column;
    }

    /* ── Top bar ── */
    .topbar {
      height: 60px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      padding: 0 28px;
      gap: 14px;
      flex-shrink: 0;
      position: relative;
      z-index: 10;
    }
    .topbar-logo {
      font-family: 'Cormorant Garamond', serif;
      font-size: 1.45rem;
      font-weight: 600;
      color: #fff;
      letter-spacing: .5px;
    }
    .topbar-logo span { color: var(--mint); }
    .topbar-badge {
      font-size: .62rem;
      font-weight: 600;
      letter-spacing: 1.6px;
      text-transform: uppercase;
      color: var(--mint);
      border: 1px solid var(--mint-glow);
      padding: 2px 9px;
      border-radius: 20px;
      background: var(--mint-dim);
    }
    .topbar-status {
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 7px;
      font-size: .78rem;
      color: var(--muted);
    }
    .dot-online {
      width: 7px; height: 7px;
      border-radius: 50%;
      background: var(--mint);
      box-shadow: 0 0 6px var(--mint);
      animation: pulse-dot 2s ease-in-out infinite;
    }
    @keyframes pulse-dot {
      0%,100% { opacity:1; } 50% { opacity:.4; }
    }

    /* ── Layout ── */
    .layout {
      flex: 1;
      display: flex;
      overflow: hidden;
    }

    /* ── Sidebar ── */
    .sidebar {
      width: var(--sidebar-w);
      background: var(--surface);
      border-right: 1px solid var(--border);
      overflow-y: auto;
      padding: 28px 22px;
      display: flex;
      flex-direction: column;
      gap: 28px;
      flex-shrink: 0;
    }
    .sidebar-section h4 {
      font-size: .65rem;
      font-weight: 600;
      letter-spacing: 1.8px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 12px;
    }
    .spec-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 7px;
    }
    .spec-pill {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: .72rem;
      font-weight: 500;
      color: var(--text);
      transition: border-color .2s, color .2s;
      cursor: default;
      text-align: center;
    }
    .spec-pill:hover { border-color: var(--mint); color: var(--mint); }

    .date-box {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      font-size: .8rem;
      line-height: 1.7;
    }
    .date-box .date-fmt {
      font-family: 'Cormorant Garamond', serif;
      font-size: 1rem;
      color: var(--gold);
    }

    .example-item {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 13px;
      font-size: .75rem;
      color: #8AAFC8;
      margin-bottom: 6px;
      cursor: pointer;
      transition: border-color .2s, color .2s, background .2s;
      line-height: 1.4;
    }
    .example-item:hover {
      border-color: var(--mint);
      background: var(--mint-dim);
      color: #fff;
    }
    .example-label {
      font-size: .6rem;
      font-weight: 600;
      letter-spacing: 1.2px;
      text-transform: uppercase;
      color: var(--muted);
      margin: 10px 0 5px;
    }

    /* ── Main chat panel ── */
    .chat-panel {
      flex: 1;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      position: relative;
    }

    /* ── Chat hero strip ── */
    .chat-hero {
      padding: 28px 36px 20px;
      border-bottom: 1px solid var(--border);
      background: linear-gradient(to right, var(--surface), var(--bg));
      flex-shrink: 0;
    }
    .chat-hero h2 {
      font-family: 'Cormorant Garamond', serif;
      font-size: 1.7rem;
      font-weight: 600;
      color: #fff;
      margin-bottom: 3px;
    }
    .chat-hero p { font-size: .82rem; color: var(--muted); }

    /* ── Messages ── */
    .messages {
      flex: 1;
      overflow-y: auto;
      padding: 28px 36px;
      display: flex;
      flex-direction: column;
      gap: 18px;
      scroll-behavior: smooth;
    }
    .messages::-webkit-scrollbar { width: 5px; }
    .messages::-webkit-scrollbar-track { background: transparent; }
    .messages::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

    /* message row */
    .msg { display: flex; gap: 12px; animation: fadeUp .25s ease-out; }
    @keyframes fadeUp {
      from { opacity:0; transform: translateY(8px); }
      to   { opacity:1; transform: translateY(0); }
    }
    .msg.user { flex-direction: row-reverse; }

    /* avatar */
    .avatar {
      width: 36px; height: 36px;
      border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 1rem;
      flex-shrink: 0;
    }
    .avatar.bot { background: var(--mint-dim); border: 1px solid var(--mint-glow); }
    .avatar.user-av { background: var(--user-bg); border: 1px solid var(--user-border); }

    /* bubble */
    .bubble {
      max-width: 68%;
      padding: 13px 18px;
      border-radius: 16px;
      font-size: .875rem;
      line-height: 1.65;
      white-space: pre-wrap;
      word-break: break-word;
    }
    .msg.assistant .bubble {
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 4px 16px 16px 16px;
    }
    .msg.user .bubble {
      background: var(--user-bg);
      border: 1px solid var(--user-border);
      color: #C8DCEE;
      border-radius: 16px 4px 16px 16px;
    }

    /* typing indicator */
    .typing { display: flex; gap: 5px; align-items: center; padding: 14px 20px; }
    .typing span {
      width: 8px; height: 8px; border-radius: 50%;
      background: var(--mint);
      animation: bounce 1.3s infinite;
    }
    .typing span:nth-child(2) { animation-delay: .18s; }
    .typing span:nth-child(3) { animation-delay: .36s; }
    @keyframes bounce {
      0%,60%,100% { transform: translateY(0); }
      30% { transform: translateY(-7px); }
    }

    /* ── Input bar ── */
    .input-bar {
      border-top: 1px solid var(--border);
      background: var(--surface);
      padding: 16px 28px;
      display: flex;
      gap: 10px;
      align-items: center;
      flex-shrink: 0;
    }
    .input-bar input {
      flex: 1;
      background: var(--surface2);
      border: 1px solid var(--border);
      border-radius: 30px;
      padding: 13px 22px;
      font-family: 'Instrument Sans', sans-serif;
      font-size: .875rem;
      color: var(--text);
      outline: none;
      transition: border-color .2s, box-shadow .2s;
    }
    .input-bar input::placeholder { color: var(--muted); }
    .input-bar input:focus {
      border-color: var(--mint);
      box-shadow: 0 0 0 3px var(--mint-dim);
    }
    .btn-send {
      width: 46px; height: 46px;
      background: var(--mint);
      border: none; border-radius: 50%;
      cursor: pointer;
      display: flex; align-items: center; justify-content: center;
      transition: transform .15s, opacity .15s, box-shadow .15s;
      flex-shrink: 0;
      box-shadow: 0 0 12px var(--mint-glow);
    }
    .btn-send:hover { transform: scale(1.08); box-shadow: 0 0 18px var(--mint-glow); }
    .btn-send:active { transform: scale(.96); }
    .btn-send svg { width: 18px; height: 18px; fill: #0A1A10; }
    .btn-clear {
      background: transparent;
      border: 1px solid var(--border);
      border-radius: 30px;
      padding: 10px 16px;
      color: var(--muted);
      font-family: 'Instrument Sans', sans-serif;
      font-size: .75rem;
      font-weight: 500;
      cursor: pointer;
      letter-spacing: .5px;
      transition: border-color .2s, color .2s;
    }
    .btn-clear:hover { border-color: #E55353; color: #E55353; }

    /* ── Error bubble ── */
    .bubble.error {
      background: rgba(229,83,83,.1);
      border-color: rgba(229,83,83,.3);
      color: #E55353;
    }
  </style>
</head>
<body>

<!-- ── Top bar ── -->
<div class="topbar">
  <div class="topbar-logo">Denta<span>Book</span></div>
  <div class="topbar-badge">AI Scheduler</div>
  <div class="topbar-status">
    <div class="dot-online"></div>
    System Online
  </div>
</div>

<!-- ── Main layout ── -->
<div class="layout">

  <!-- Sidebar -->
  <aside class="sidebar">

    <div class="sidebar-section">
      <h4>Specializations</h4>
      <div class="spec-grid">
        <div class="spec-pill">General</div>
        <div class="spec-pill">Oral Surgeon</div>
        <div class="spec-pill">Orthodontist</div>
        <div class="spec-pill">Cosmetic</div>
        <div class="spec-pill">Prostho</div>
        <div class="spec-pill">Pediatric</div>
        <div class="spec-pill">Emergency</div>
      </div>
    </div>

    <div class="sidebar-section">
      <h4>Date &amp; Time Format</h4>
      <div class="date-box">
        <div class="date-fmt">M/D/YYYY H:MM</div>
        <span style="color:var(--muted);font-size:.73rem;">Example: </span>
        <code style="color:var(--gold);font-size:.8rem;">5/10/2026 9:00</code>
      </div>
    </div>

    <div class="sidebar-section">
      <h4>Quick Examples</h4>
      <div class="example-label">Availability</div>
      <div class="example-item" onclick="fillInput(this)">Show available orthodontist slots</div>
      <div class="example-item" onclick="fillInput(this)">Any general dentists on 5/10/2026?</div>
      <div class="example-label">Booking</div>
      <div class="example-item" onclick="fillInput(this)">Book patient 1000082 with Emily Johnson on 5/10/2026 9:00</div>
      <div class="example-item" onclick="fillInput(this)">Schedule an oral surgeon for patient 1000082</div>
      <div class="example-label">Manage</div>
      <div class="example-item" onclick="fillInput(this)">Reschedule patient 1000082 from 5/10/2026 9:00 to 5/12/2026 10:00</div>
      <div class="example-item" onclick="fillInput(this)">Cancel appointment for patient 1000082 at 5/10/2026 9:00</div>
    </div>

  </aside>

  <!-- Chat panel -->
  <div class="chat-panel">

    <div class="chat-hero">
      <h2>Dental Appointment Assistant</h2>
      <p>Book, reschedule, or cancel appointments with a simple message</p>
    </div>

    <div class="messages" id="messages">
      <!-- Welcome message -->
      <div class="msg assistant">
        <div class="avatar bot">🦷</div>
        <div class="bubble">
Hello! I'm your DentaBook scheduling assistant.

I can help you:
• Check available slots by specialization or doctor
• Book new appointments
• Reschedule or cancel existing appointments

How can I help you today?
        </div>
      </div>
    </div>

    <div class="input-bar">
      <input
        type="text"
        id="msgInput"
        placeholder="Ask about availability, bookings, or cancellations…"
        autocomplete="off"
      />
      <button class="btn-clear" id="clearBtn">Clear</button>
      <button class="btn-send" id="sendBtn" title="Send">
        <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
          <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
        </svg>
      </button>
    </div>

  </div><!-- /chat-panel -->
</div><!-- /layout -->

<script>
  const messagesEl = document.getElementById('messages');
  const inputEl    = document.getElementById('msgInput');
  const sendBtn    = document.getElementById('sendBtn');
  const clearBtn   = document.getElementById('clearBtn');
  let isBusy = false;

  function scrollBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function addMessage(role, text, isError = false) {
    const row = document.createElement('div');
    row.className = `msg ${role}`;

    const av = document.createElement('div');
    av.className = `avatar ${role === 'user' ? 'user-av' : 'bot'}`;
    av.textContent = role === 'user' ? '👤' : '🦷';

    const bbl = document.createElement('div');
    bbl.className = `bubble${isError ? ' error' : ''}`;
    bbl.textContent = text;

    row.appendChild(av);
    row.appendChild(bbl);
    messagesEl.appendChild(row);
    scrollBottom();
    return bbl;
  }

  function addTyping() {
    const row = document.createElement('div');
    row.className = 'msg assistant';
    row.id = 'typing-row';

    const av = document.createElement('div');
    av.className = 'avatar bot';
    av.textContent = '🦷';

    const bbl = document.createElement('div');
    bbl.className = 'bubble';
    bbl.innerHTML = '<div class="typing"><span></span><span></span><span></span></div>';

    row.appendChild(av);
    row.appendChild(bbl);
    messagesEl.appendChild(row);
    scrollBottom();
    return row;
  }

  function removeTyping() {
    const el = document.getElementById('typing-row');
    if (el) el.remove();
  }

  function setBusy(val) {
    isBusy = val;
    inputEl.disabled = val;
    sendBtn.disabled = val;
    sendBtn.style.opacity = val ? '.5' : '1';
  }

  async function sendMessage() {
    const text = inputEl.value.trim();
    if (!text || isBusy) return;

    addMessage('user', text);
    inputEl.value = '';
    setBusy(true);

    const typingRow = addTyping();

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      });

      removeTyping();

      if (!res.ok) throw new Error(`Server error ${res.status}`);
      const data = await res.json();
      addMessage('assistant', data.response || 'Sorry, I could not process that.');

    } catch (err) {
      removeTyping();
      addMessage('assistant', `❌ ${err.message}`, true);
    } finally {
      setBusy(false);
      inputEl.focus();
    }
  }

  function fillInput(el) {
    inputEl.value = el.textContent;
    inputEl.focus();
  }

  sendBtn.addEventListener('click', sendMessage);
  clearBtn.addEventListener('click', () => {
    if (!confirm('Clear the conversation?')) return;
    messagesEl.innerHTML = '';
    addMessage('assistant', 'Conversation cleared. How can I help you?');
  });
  inputEl.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
  });
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE


@app.post("/api/chat")
async def chat(request: MessageRequest):
    try:
        messages = [HumanMessage(content=request.message)]
        full_response = ""

        for event_type, data in dental_graph.stream(
            {"messages": messages},
            stream_mode=["messages", "values"],
            config={"recursion_limit": 20},
        ):
            if event_type == "messages":
                chunk, _meta = data
                if (
                    hasattr(chunk, "content")
                    and chunk.content
                    and not getattr(chunk, "tool_calls", None)
                ):
                    full_response += chunk.content

        return MessageResponse(
            response=full_response or "I couldn't process your request. Please try again."
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "DentaBook"}


if __name__ == "__main__":
    import uvicorn

    print("""
    ╔══════════════════════════════════════════════════════╗
    ║          DentaBook — Dental Appointment System       ║
    ║                                                      ║
    ║  🌐  http://localhost:8000                          ║
    ║  Press Ctrl+C to stop                               ║
    ╚══════════════════════════════════════════════════════╝
    """)
    uvicorn.run(app, host="0.0.0.0", port=8000)