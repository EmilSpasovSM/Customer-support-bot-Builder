from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Sequence

Route = Literal["product_info", "order_status", "clarify"]


@dataclass(frozen=True)
class PlanStep:
    """A single step in the plan.

    Module 1 connective tissue object.
    """

    kind: Literal["retrieval", "tool", "llm", "clarify"]
    name: str
    inputs: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Plan:
    route: Route
    steps: tuple[PlanStep, ...]
    reason: str
    order_id: str | None = None


@dataclass(frozen=True)
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass(frozen=True)
class ToolResult:
    """Structured tool output (plus echo of the call).

    Module 1 connective tissue object.
    """

    ok: bool
    name: str
    args: dict[str, Any]
    payload: dict[str, Any]


@dataclass(frozen=True)
class RetrievalResult:
    product_id: str
    score: float
    title: str
    snippet: str


@dataclass(frozen=True)
class Retrieval:
    results: tuple[RetrievalResult, ...]
    context_text: str

    @property
    def product_ids(self) -> list[str]:
        return [r.product_id for r in self.results]


@dataclass
class AgentState:
    """State carried across the nodes.

    Module 1 connective tissue object.
    """

    user_text: str
    plan: Plan | None = None
    retrieval: Retrieval | None = None
    tool_call: ToolCall | None = None
    tool_result: ToolResult | None = None
    llm_answer: str | None = None
    final_text: str | None = None


@dataclass(frozen=True)
class ModelCallSummary:
    provider: Literal["openai_compatible"]
    base_url: str
    model: str
    system_chars: int
    user_chars: int


@dataclass
class DebugInfo:
    route: Route | None = None
    extracted_order_id: str | None = None
    retrieval_product_ids: list[str] = field(default_factory=list)
    tool_result_ok: bool | None = None
    tool_result_payload_keys: list[str] = field(default_factory=list)
    model_call: ModelCallSummary | None = None


@dataclass(frozen=True)
class AgentOutput:
    text: str
    route: Route
    retrieved_product_ids: Sequence[str] = ()
    tool_call: ToolCall | None = None
    debug: DebugInfo | None = None
