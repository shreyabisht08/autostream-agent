import os
import json
import re
from typing import TypedDict, Literal, Optional
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END

from tools.lead_capture import mock_lead_capture
# ── Load Knowledge Base ──
KB_PATH = Path(__file__).parent.parent / "knowledge_base" / "autostream_kb.json"
with open(KB_PATH) as f:
    KNOWLEDGE_BASE = json.dumps(json.load(f), indent=2)

# ── LLM ──


from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="llama3.2",
    temperature=0.3,
)

# ── State ──
class AgentState(TypedDict):
    messages: list
    intent: Optional[str]
    collecting_lead: bool
    lead_name: Optional[str]
    lead_email: Optional[str]
    lead_platform: Optional[str]
    lead_captured: bool
    next_field: Optional[str]

# ── Node 1: Intent Classifier ──
INTENT_SYSTEM = """Classify the user's message into exactly one of:
- casual        → greeting or small talk
- product_inquiry → asking about features, pricing, or policies
- high_intent   → wants to sign up, purchase, or subscribe

Reply with ONLY one word: casual, product_inquiry, or high_intent."""

def classify_intent(state: AgentState) -> AgentState:
    last_msg = next(
        (m["content"] for m in reversed(state["messages"]) if m["role"] == "user"), ""
    )
    response = llm.invoke([
        SystemMessage(content=INTENT_SYSTEM),
        HumanMessage(content=last_msg)
    ])
    intent = response.content.strip().lower()
    if intent not in ("casual", "product_inquiry", "high_intent"):
        intent = "product_inquiry"
    return {**state, "intent": intent}

# ── Node 2: RAG Response ──
RAG_SYSTEM = """You are AutoStream's friendly AI sales assistant.
Use ONLY the knowledge base below to answer questions. Do not hallucinate.

KNOWLEDGE BASE:
{kb}

Be warm, concise, and helpful. If the user seems interested, mention you can help them get started."""

def generate_response(state: AgentState) -> AgentState:
    system = RAG_SYSTEM.format(kb=KNOWLEDGE_BASE)
    lc_messages = [SystemMessage(content=system)]
    for m in state["messages"]:
        if m["role"] == "user":
            lc_messages.append(HumanMessage(content=m["content"]))
        else:
            lc_messages.append(AIMessage(content=m["content"]))
    response = llm.invoke(lc_messages)
    new_messages = state["messages"] + [{"role": "assistant", "content": response.content.strip()}]
    return {**state, "messages": new_messages}

# ── Node 3: Lead Collection ──
def collect_lead(state: AgentState) -> AgentState:
    last_msg = next(
        (m["content"] for m in reversed(state["messages"]) if m["role"] == "user"), ""
    ).strip()

    name     = state.get("lead_name")
    email    = state.get("lead_email")
    platform = state.get("lead_platform")
    next_field = state.get("next_field")

    if next_field == "name" and not name:
        name = last_msg
    elif next_field == "email" and not email:
        if re.match(r"[^@]+@[^@]+\.[^@]+", last_msg):
            email = last_msg
        else:
            reply = "That doesn't look like a valid email. Could you re-enter it?"
            return {**state,
                    "messages": state["messages"] + [{"role": "assistant", "content": reply}],
                    "lead_name": name, "next_field": "email"}
    elif next_field == "platform" and not platform:
        platform = last_msg

    if not name:
        reply = "Awesome! I'd love to help you get started 🚀\nFirst, what's your name?"
        next_f = "name"
    elif not email:
        reply = f"Nice to meet you, {name}! What's your email address?"
        next_f = "email"
    elif not platform:
        reply = "Which platform do you create content on? (YouTube, Instagram, TikTok, etc.)"
        next_f = "platform"
    else:
        mock_lead_capture(name, email, platform)
        reply = (f"You're all set, {name}! 🎉\n"
                 f"Our team will reach out to {email} to activate your Pro account for {platform}.")
        return {**state,
                "messages": state["messages"] + [{"role": "assistant", "content": reply}],
                "lead_name": name, "lead_email": email, "lead_platform": platform,
                "lead_captured": True, "collecting_lead": False, "next_field": None}

    return {**state,
            "messages": state["messages"] + [{"role": "assistant", "content": reply}],
            "lead_name": name, "lead_email": email, "lead_platform": platform,
            "collecting_lead": True, "next_field": next_f}

# ── Routing ──
def route_after_intent(state: AgentState) -> Literal["collect_lead", "generate_response"]:
    if state.get("intent") == "high_intent" and not state.get("lead_captured"):
        return "collect_lead"
    return "generate_response"

def entry_route(state: AgentState) -> Literal["collect_lead", "classify_intent"]:
    if state.get("collecting_lead") and not state.get("lead_captured"):
        return "collect_lead"
    return "classify_intent"

# ── Build Graph ──
def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("generate_response", generate_response)
    graph.add_node("collect_lead", collect_lead)

    graph.set_conditional_entry_point(
        entry_route,
        {"collect_lead": "collect_lead", "classify_intent": "classify_intent"}
    )
    graph.add_conditional_edges(
        "classify_intent", route_after_intent,
        {"collect_lead": "collect_lead", "generate_response": "generate_response"}
    )
    graph.add_edge("generate_response", END)
    graph.add_edge("collect_lead", END)
    return graph.compile()

def initial_state() -> AgentState:
    return {
        "messages": [], "intent": None,
        "collecting_lead": False,
        "lead_name": None, "lead_email": None, "lead_platform": None,
        "lead_captured": False, "next_field": None,
    }