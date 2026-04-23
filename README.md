# AutoStream AI Sales Agent
### Social-to-Lead Agentic Workflow · Built for ServiceHive / Inflx

This is a conversational AI agent I built for the ServiceHive Inflx assignment. It's designed to chat with potential customers, answer their questions about AutoStream's pricing and features, figure out when someone is genuinely interested in signing up, and then collect their details — all in one natural conversation flow.

Under the hood it uses **LangGraph** for conversation logic, **Ollama (LLaMA 3.2)** as the local LLM, and a simple JSON knowledge base for RAG.

---

## 🚀 How to Run Locally

### What you'll need
- Python 3.9 or higher
- [Ollama](https://ollama.com) downloaded and installed on your machine

### Step 1 — Clone the repo
```bash
git clone https://github.com/your-username/autostream-agent.git
cd autostream-agent
```

### Step 2 — Set up a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3 — Install all dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Download the AI model
```bash
ollama pull llama3.2
```
This is about 2GB so it might take a few minutes depending on your internet speed.

### Step 5 — Make sure Ollama is running
After installing Ollama on Windows, it usually starts automatically and sits in your system tray near the clock. If you don't see it, run:
```bash
ollama serve
```
Keep that terminal open and open a new one for the next step.

### Step 6 — Launch the app
```bash
streamlit run streamlit_app.py
```
Your browser should open automatically at **http://localhost:8501**. If it doesn't, just open that URL manually.

### Want to use the terminal version instead?
```bash
python main.py
```

---

## 🏗️ Architecture Explanation

### Why I chose LangGraph

When I was deciding between LangGraph and AutoGen, the main thing I kept thinking about was control. This agent needs to follow a very specific flow — first understand what the user wants, then either answer their question or start collecting their details for lead capture. That kind of strict, step-by-step logic is exactly what LangGraph is good at.

With LangGraph, I can define exactly which node runs when, and under what conditions the conversation moves from one stage to the next. Every routing decision is visible in the code, which made it much easier to debug and reason about.

AutoGen is great for scenarios where you have multiple agents collaborating on open-ended tasks, but that felt like overkill here. Using it for a single-agent sales workflow would've made the code harder to follow and harder to control — especially when it comes to making sure the lead capture tool doesn't fire before all three fields are collected.

### How state is managed

Every piece of information about the ongoing conversation is stored in a `TypedDict` called `AgentState`. This gets passed into the graph on every turn and updated as the conversation progresses. Here's what it tracks:

- **`messages`** — the full conversation history so the LLM always has context of what's been said
- **`intent`** — what the user is trying to do right now (`casual`, `product_inquiry`, or `high_intent`)
- **`collecting_lead`** — once this is true, the graph stops re-classifying intent and just focuses on collecting the remaining fields
- **`lead_name`, `lead_email`, `lead_platform`** — filled in one at a time as the user provides them
- **`lead_captured`** — flips to true once `mock_lead_capture()` has been called, making sure it never fires twice or too early

This setup means the agent always knows exactly where it is in the conversation, and the lead collection flow never gets confused or restarted mid-way.

---

## 📱 WhatsApp Deployment via Webhooks

Deploying this agent on WhatsApp is very doable. Here's how I'd approach it:

### Step 1 — Create a Meta WhatsApp Business App
Go to [developers.facebook.com](https://developers.facebook.com), create a new app, and enable the WhatsApp Business API. You'll get an access token and a phone number ID which you'll need later to send messages back to users.

### Step 2 — Build a small webhook server
I'd use FastAPI (or Flask) to create a server with two routes:

- `GET /webhook` — this handles the one-time verification challenge Meta sends when you register your webhook URL
- `POST /webhook` — this is where the actual magic happens; every time a user messages your WhatsApp number, Meta sends the message payload here

```python
@app.post("/webhook")
async def receive_message(payload: dict):
    # Extract the sender's phone number and their message
    phone = payload["entry"][0]["changes"][0]["value"]["messages"][0]["from"]
    text  = payload["entry"][0]["changes"][0]["value"]["messages"][0]["text"]["body"]

    # Load this user's conversation state from Redis (or start fresh)
    state = redis.get(phone) or initial_state()
    state["messages"].append({"role": "user", "content": text})

    # Run it through the LangGraph agent
    state = graph.invoke(state)

    # Grab the agent's reply
    reply = next(m["content"] for m in reversed(state["messages"]) if m["role"] == "assistant")

    # Save the updated state back to Redis for next time
    redis.set(phone, state)

    # Send the reply back to the user on WhatsApp
    send_whatsapp_message(phone, reply)
```

### Step 3 — Store each user's state in Redis
Since every WhatsApp message comes in as a separate HTTP request, we need somewhere to remember the conversation between messages. I'd use Redis with the user's phone number as the key. That way each person has their own private conversation state that persists even if the server restarts.

### Step 4 — Register the webhook with Meta
In the Meta Developer Console, paste in your server's public HTTPS URL and subscribe to the `messages` event. Meta will send a verification request first to confirm your server is reachable.

### Step 5 — Deploy the server
The server needs to be publicly accessible over HTTPS — a local machine won't work here. I'd deploy it on something like **Railway or Render** (both have free tiers) which also handle HTTPS automatically.



## 📁 Project Structure
autostream_agent/
├── streamlit_app.py             ← the main web UI
├── main.py                      ← terminal/CLI version
├── requirements.txt             ← all dependencies
├── README.md                    ← you're reading this
├── knowledge_base/
│   └── autostream_kb.json       ← pricing, policies, FAQs
├── agent/
│   ├── init.py
│   └── autostream_agent.py      ← all the LangGraph logic
└── tools/
├── init.py
└── lead_capture.py          ← the mock lead capture function


---

## ✅ Evaluation Checklist

| Criterion | What I built |
|---|---|
| Intent detection | A dedicated classifier node that categorizes every message into one of three intents |
| RAG-powered answers | Knowledge base loaded at startup and injected into the system prompt — no hallucination |
| State across turns | `AgentState` TypedDict carries full context across every turn of the conversation |
| Tool calling guard | `lead_captured` flag plus sequential field collection makes sure the tool never fires early |
| Code clarity | Each concern is separated into its own node or file with comments throughout |
| Deployability | Full WhatsApp webhook integration plan documented above |