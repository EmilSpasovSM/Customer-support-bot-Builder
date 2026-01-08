from __future__ import annotations

from dataclasses import dataclass

from src.agent.types import AgentOutput, DebugInfo, Plan, Retrieval, ToolCall, ToolResult


@dataclass(frozen=True)
class Reporter:
    """Reporter: formats user-facing response."""

    def render(
        self,
        *,
        user_text: str,
        plan: Plan,
        retrieval: Retrieval | None,
        llm_answer: str | None,
        tool_call: ToolCall | None,
        tool_result: ToolResult | None,
        debug: DebugInfo | None,
    ) -> AgentOutput:
        if plan.route == "clarify":
            return AgentOutput(
                text="I can help with that—what is your order id? (Example format: A1234)",
                route=plan.route,
                retrieved_product_ids=(),
                tool_call=None,
                debug=debug,
            )

        if plan.route == "order_status":
            if not tool_result:
                txt = "I couldn't look up the order status right now. Please try again."
            elif not tool_result.ok:
                oid = (plan.order_id or "").strip() or "that"
                txt = f"I couldn't find an order with id {oid}. Please double-check the id and try again."
            else:
                p = tool_result.payload
                status = p.get("status", "unknown")
                eta = p.get("estimated_delivery")
                if eta:
                    txt = f"Order {plan.order_id}: {status}. Estimated delivery: {eta}."
                else:
                    txt = f"Order {plan.order_id}: {status}."

            return AgentOutput(
                text=txt,
                route=plan.route,
                retrieved_product_ids=(),
                tool_call=tool_call,
                debug=debug,
            )

        # product_info
        answer = (llm_answer or "").strip()
        if not answer:
            answer = "I’m not sure yet—could you tell me which product you mean?"

        return AgentOutput(
            text=answer,
            route=plan.route,
            retrieved_product_ids=tuple(retrieval.product_ids) if retrieval else (),
            tool_call=None,
            debug=debug,
        )
