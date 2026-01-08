from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI

from src.agent.types import ModelCallSummary, Plan, ToolCall, ToolResult
from src.llm_client import generate_text
from src.tools.order_status import getOrderStatus


SYSTEM_PROMPT = (
    "You are a helpful customer support assistant. "
    "If the context does not contain the answer, say you don't know and ask a clarifying question. "
    "Be concise."
)


@dataclass(frozen=True)
class Executor:
    """Executor: performs tool calls or model calls based on plan."""

    llm_client: OpenAI
    model: str
    base_url: str

    def run(self, *, user_text: str, plan: Plan, retrieval_context: str | None) -> tuple[str | None, ToolCall | None, ToolResult | None, ModelCallSummary | None]:
        if plan.route == "clarify":
            return None, None, None, None

        if plan.route == "order_status":
            order_id = plan.order_id or ""
            tool_call = ToolCall(name="getOrderStatus", args={"order_id": order_id})
            payload = getOrderStatus(order_id)
            tool_result = ToolResult(ok=bool(payload.get("ok")), name=tool_call.name, args=tool_call.args, payload=payload)
            return None, tool_call, tool_result, None

        # product_info
        context = retrieval_context or ""
        user_prompt = (
            f"Customer question:\n{user_text.strip()}\n\n"
            f"Relevant product catalog context (may be empty):\n{context.strip()}\n\n"
            "Answer the customer."
        )

        answer = generate_text(
            client=self.llm_client,
            model=self.model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
        summary = ModelCallSummary(
            provider="openai_compatible",
            base_url=self.base_url,
            model=self.model,
            system_chars=len(SYSTEM_PROMPT),
            user_chars=len(user_prompt),
        )
        return answer, None, None, summary
