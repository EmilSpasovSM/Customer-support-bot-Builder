from __future__ import annotations

from typing import Any, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.agent.run_manager import build_run_manager

app = FastAPI(title="Auralis Support API", version="0.1.0")

# Minimal CORS for local dev (Next.js -> FastAPI).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    debug: bool = False


class ChatResponse(BaseModel):
    text: str
    route: str
    retrieved_product_ids: list[str]
    tool_call: Optional[dict[str, Any]] = None
    raw: Optional[dict[str, Any]] = None


_rm = build_run_manager(products_path="data/products.json")


@app.get("/health")
def health() -> dict[str, str]:
    return {"ok": "true"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    # Note: CLI/agent DEBUG is env-driven. This request flag only controls whether we include a raw debug stub.
    out = _rm.run_turn(req.text)

    raw: Optional[dict[str, Any]] = None
    if req.debug:
        raw = {
            "note": "Set DEBUG=1 to enable server-side debug prints.",
        }

    return ChatResponse(
        text=out.text,
        route=out.route,
        retrieved_product_ids=list(out.retrieved_product_ids),
        tool_call=(out.tool_call.__dict__ if out.tool_call else None),
        raw=raw,
    )
