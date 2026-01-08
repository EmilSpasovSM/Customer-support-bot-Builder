# Smart Customer Support Bot (Velocity / OpenAI-compatible)

Customer support bot with a **generic chat loop** and a clean “Module 1: Refactoring the Prototype” architecture.

Provider contract:
- Uses Velocity via **OpenAI-compatible** APIs at [`OPENAI_BASE_URL`](README.md:27)
- **No OpenAI key required** (Velocity key only)
- **Does not use Assistants API** (no `client.beta.assistants/threads/runs`)

---

## Architecture: “Anatomy of an Agent” (Module 1)

Core modules:
- Planner: [`Planner.plan()`](src/agent/planner.py:21)
- ContextBuilder: [`ContextBuilder.build()`](src/agent/context_builder.py:15)
- Executor (tool + model): [`Executor.run()`](src/agent/executor.py:26)
- Reporter: [`Reporter.render()`](src/agent/reporter.py:10)
- Orchestrator: [`RunManager.run_turn()`](src/agent/run_manager.py:28)

Connective tissue objects:
- [`PlanStep`](src/agent/types.py:12)
- [`ToolResult`](src/agent/types.py:42)
- [`AgentState`](src/agent/types.py:73)

LLM calls are centralized in [`src/llm_client.py`](src/llm_client.py:1).

---

## Setup

1) Create a virtualenv and install deps:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2) Configure environment:

- Copy [`.env.example`](.env.example:1) to [`.env`](.env:1)
- Set the Velocity/OpenAI-compatible variables:

```ini
OPENAI_API_KEY=...               # your Velocity API key
OPENAI_BASE_URL=https://chat.velocity.online/api/v1/
MODEL=openai.openai/gpt-5.2      # optional
DEBUG=0
```

Notes:
- All secrets come from env vars (no hardcoded keys).
- If `OPENAI_API_KEY` is missing, you’ll get a helpful error from [`load_llm_config()`](src/llm_client.py:20).

---

## Run

### CLI

```bash
python -m src.main
```

Exit with `exit`.

### API server (FastAPI)

```bash
uvicorn src.server:app --reload --port 8000
```

Then `POST http://localhost:8000/chat` with JSON:

```json
{ "text": "Where is my order A1002?" }
```

### Debugging / observability

Set `DEBUG=1` to print:
- chosen route
- extracted `order_id`
- retrieval hits (product ids)
- tool result ok + payload keys
- model call payload summary (model/base_url + prompt sizes; no secrets)

Windows example:

```bash
set DEBUG=1
python -m src.main
```

---

## Example interactions (examples only; logic is generic)

### Product Q&A

**User:** `Tell me about the Aurora headset`

**Bot:** (uses retrieval from [`data/products.json`](data/products.json:1) and answers)

### Order status with id

**User:** `What is the status of my order A1002?`

**Bot:** `Order A1002: shipped. Estimated delivery: ...`

### Order status missing id

**User:** `What is the status of my order?`

**Bot:** `I can help with that—what is your order id? (Example format: A1234)`

---

## Tests

Run:

```bash
pytest -q
```

Covered behaviors:
- routing order vs product vs clarify
- retrieval returns relevant product context
- executor handles unknown order ids gracefully
- reporter formats user-facing output
