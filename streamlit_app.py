from dotenv import load_dotenv
load_dotenv()
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from agent.autostream_agent import build_graph, initial_state

st.set_page_config(
    page_title="AutoStream AI Assistant",
    page_icon="🎬",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

:root {
    --accent: #e8ff47;
    --accent2: #47ffb2;
    --bg: #0a0a0f;
    --card: #16161f;
    --border: #ffffff20;
    --muted: #b0b0c0;
}

.stApp { background: #0a0a0f; font-family: 'DM Sans', sans-serif; }

.app-header {
    display: flex; align-items: center; gap: 12px;
    padding: 0 0 20px 0; border-bottom: 1px solid var(--border); margin-bottom: 24px;
}
.logo-icon {
    width: 42px; height: 42px; background: var(--accent);
    border-radius: 12px; display: flex; align-items: center;
    justify-content: center; font-size: 22px;
}
.logo-title { font-family: 'Syne', sans-serif; font-size: 22px; font-weight: 800; color: #f0f0f5; letter-spacing: -0.5px; }
.logo-title span { color: var(--accent); }
.online-badge { margin-left: auto; display: flex; align-items: center; gap: 6px; font-size: 12px; color: #c0c0d0; }

.sidebar-label { font-size: 10px; font-weight: 600; letter-spacing: 1.5px; color: #b0b0c0; text-transform: uppercase; margin-bottom: 8px; }
.info-card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px; margin-bottom: 16px; }

.intent-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; }
.intent-casual { background: #3b82f615; color: #60a5fa; }
.intent-product { background: #f59e0b15; color: #fbbf24; }
.intent-high { background: #e8ff4720; color: #e8ff47; }
.intent-none { background: #ffffff08; color: #b0b0c0; }

.lead-row { display: flex; flex-direction: column; gap: 2px; margin-bottom: 10px; }
.lead-field-label { font-size: 10px; color: #b0b0c0; text-transform: uppercase; letter-spacing: 0.8px; }
.lead-field-value { font-size: 13px; color: #f0f0f5; font-weight: 500; }
.lead-field-empty { font-size: 13px; color: #a0a0b5; font-style: italic; font-weight: 400; }
.captured-card {
    background: #47ffb212; border: 1px solid #47ffb230; border-radius: 10px;
    padding: 10px 14px; font-size: 13px; color: #47ffb2; font-weight: 600; text-align: center; margin-top: 4px;
}

.msg-user { display: flex; justify-content: flex-end; margin: 8px 0; }
.msg-bot { display: flex; justify-content: flex-start; margin: 8px 0; gap: 10px; align-items: flex-start; }
.bot-avatar {
    width: 32px; height: 32px; min-width: 32px; background: var(--accent);
    border-radius: 10px; display: flex; align-items: center; justify-content: center;
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 11px; color: #000;
}
.bubble-user {
    background: #1e1e2e; border: 1px solid var(--border);
    border-radius: 18px; border-top-right-radius: 4px;
    padding: 10px 16px; font-size: 14px; color: #f0f0f5; max-width: 75%; line-height: 1.6;
}
.bubble-bot {
    background: #13131a; border: 1px solid var(--border);
    border-radius: 18px; border-top-left-radius: 4px;
    padding: 10px 16px; font-size: 14px; color: #f0f0f5; max-width: 75%; line-height: 1.6;
}

.typing-bubble {
    display: flex; align-items: center; gap: 6px; padding: 12px 16px;
    background: #13131a; border: 1px solid var(--border);
    border-radius: 18px; border-top-left-radius: 4px; width: fit-content;
}
.typing-dot { width: 7px; height: 7px; border-radius: 50%; background: #b0b0c0; animation: typingBounce 1.2s infinite; }
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingBounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
    30% { transform: translateY(-6px); opacity: 1; }
}

.chat-container {
    height: 460px; overflow-y: auto; padding: 8px 4px;
    scrollbar-width: thin; scrollbar-color: #ffffff12 transparent;
}

.stTextInput > div > div > input {
    background: #16161f !important; border: 1px solid #ffffff20 !important;
    border-radius: 12px !important; color: #f0f0f5 !important;
    font-family: 'DM Sans', sans-serif !important; font-size: 14px !important; padding: 12px 16px !important;
}
.stTextInput > div > div > input:focus { border-color: #e8ff4740 !important; box-shadow: none !important; }
.stTextInput > div > div > input::placeholder { color: #b0b0c0 !important; }

.stButton > button {
    background: var(--accent) !important; color: #000 !important; border: none !important;
    border-radius: 12px !important; font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important; font-size: 14px !important; padding: 10px 24px !important;
    transition: all 0.2s !important; width: 100% !important;
}
.stButton > button:hover { background: #d4eb3a !important; }
hr { border-color: var(--border) !important; }
</style>
""", unsafe_allow_html=True)


# ── Session state init ──
if "graph" not in st.session_state:
    st.session_state.graph = build_graph()
if "agent_state" not in st.session_state:
    st.session_state.agent_state = initial_state()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "last_sent" not in st.session_state:
    st.session_state.last_sent = ""


# ── Header ──
st.markdown("""
<div class="app-header">
  <div class="logo-icon">🎬</div>
  <div class="logo-title">Auto<span>Stream</span></div>
  <div class="online-badge">🟢 &nbsp;AI Online</div>
</div>
""", unsafe_allow_html=True)


# ── Layout ──
sidebar, chat_col = st.columns([1, 2.8])


# ════════════════════════════════
# SIDEBAR
# ════════════════════════════════
with sidebar:
    st.markdown('<div class="sidebar-label">Detected Intent</div>', unsafe_allow_html=True)
    intent = st.session_state.agent_state.get("intent")
    intent_map = {
        "casual":          ("Casual 👋",          "intent-casual"),
        "product_inquiry": ("Product Inquiry 🔍",  "intent-product"),
        "high_intent":     ("High Intent 🚀",      "intent-high"),
    }
    label, css = intent_map.get(intent, ("Waiting...", "intent-none"))
    st.markdown(f'<div class="info-card"><span class="intent-badge {css}">{label}</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Lead Progress</div>', unsafe_allow_html=True)
    state = st.session_state.agent_state
    name     = state.get("lead_name")
    email    = state.get("lead_email")
    platform = state.get("lead_platform")
    captured = state.get("lead_captured", False)

    def field_html(lbl, value):
        if value:
            return f'<div class="lead-row"><div class="lead-field-label">{lbl}</div><div class="lead-field-value">{value}</div></div>'
        return f'<div class="lead-row"><div class="lead-field-label">{lbl}</div><div class="lead-field-empty">—</div></div>'

    captured_html = '<div class="captured-card">✅ Lead Captured!</div>' if captured else ''
    st.markdown(f"""
    <div class="info-card">
        {field_html("Name", name)}
        {field_html("Email", email)}
        {field_html("Platform", platform)}
        {captured_html}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    if st.button("↺ Reset Conversation"):
        st.session_state.agent_state = initial_state()
        st.session_state.chat_history = []
        st.session_state.last_sent = ""
        st.rerun()

    st.markdown('<div class="sidebar-label" style="margin-top:8px">Quick Start</div>', unsafe_allow_html=True)
    for s in ["What plans do you offer?", "What's included in Pro?", "What is the refund policy?", "I want to sign up for Pro"]:
        if st.button(s, key=f"chip_{s}"):
            st.session_state._quick_msg = s
            st.rerun()


# ════════════════════════════════
# CHAT COLUMN
# ════════════════════════════════
with chat_col:

    # ── Chat history placeholder ──
    chat_placeholder = st.empty()

    def render_chat(extra_html=""):
        """Render the full chat history plus any extra HTML (typing indicator)."""
        html = '<div class="chat-container">'
        if not st.session_state.chat_history:
            html += """
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                        height:100%;gap:12px;padding:40px;text-align:center;">
                <div style="font-size:48px">🎬</div>
                <div style="font-family:'Syne',sans-serif;font-size:18px;color:#f0f0f5;font-weight:700">
                    Welcome to AutoStream
                </div>
                <div style="font-size:14px;max-width:300px;line-height:1.6;color:#c0c0d0;">
                    Ask me about pricing, features, or click a suggestion to get started.
                </div>
            </div>"""
        else:
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    html += f'<div class="msg-user"><div class="bubble-user">{msg["content"]}</div></div>'
                else:
                    html += f'<div class="msg-bot"><div class="bot-avatar">AS</div><div class="bubble-bot">{msg["content"]}</div></div>'
        html += extra_html
        html += '</div>'
        chat_placeholder.markdown(html, unsafe_allow_html=True)

    # Initial render
    render_chat()

    # ── Input area ──
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    input_col, btn_col = st.columns([5, 1])

    with input_col:
        user_input = st.text_input(
            label="message",
            placeholder="Type a message and press Enter or click Send...",
            label_visibility="collapsed",
            key="chat_input",
        )
    with btn_col:
        send_clicked = st.button("Send ➤")

    # ── Decide what to send ──
    quick_msg = st.session_state.pop("_quick_msg", None)
    message_to_send = None

    if quick_msg:
        message_to_send = quick_msg
    elif user_input.strip() and user_input.strip() != st.session_state.last_sent:
        # Fires on both Enter key and Send button click
        message_to_send = user_input.strip()

    # ── Process message ──
    if message_to_send:
        st.session_state.last_sent = message_to_send

        # 1. Add user message to history
        st.session_state.chat_history.append({"role": "user", "content": message_to_send})

        # 2. Show chat with user message + typing indicator
        render_chat("""
        <div class="msg-bot" style="margin-top:8px">
            <div class="bot-avatar">AS</div>
            <div class="typing-bubble">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
        """)

        # 3. Run agent
        state = st.session_state.agent_state
        state["messages"] = state["messages"] + [{"role": "user", "content": message_to_send}]
        state = st.session_state.graph.invoke(state)
        st.session_state.agent_state = state

        # 4. Add reply and re-render clean chat
        last_reply = next(
            (m["content"] for m in reversed(state["messages"]) if m["role"] == "assistant"), ""
        )
        st.session_state.chat_history.append({"role": "assistant", "content": last_reply})

        # 5. Re-render without typing indicator then rerun to clear input
        render_chat()
        st.rerun()