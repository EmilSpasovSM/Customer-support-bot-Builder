from __future__ import annotations

import re
from dataclasses import dataclass

from src.agent.types import Plan, PlanStep, Route


_ORDER_ID_RE = re.compile(r"\b[Aa]\d{4,}\b")


def extract_order_id(text: str) -> str | None:
    m = _ORDER_ID_RE.search(text)
    return m.group(0).upper() if m else None


@dataclass(frozen=True)
class Planner:
    """Planner: analyze user input and decide the route.

    Deterministic heuristics (no model call) to keep testability.
    """

    def plan(self, user_text: str) -> Plan:
        t = user_text.lower()
        looks_like_order = any(k in t for k in ("order", "shipment", "shipping", "delivery", "deliver", "tracking"))

        order_id = extract_order_id(user_text)
        if looks_like_order and not order_id:
            return Plan(
                route="clarify",
                steps=(PlanStep(kind="clarify", name="ask_for_order_id"),),
                reason="Order question without an order id.",
                order_id=None,
            )

        if looks_like_order and order_id:
            return Plan(
                route="order_status",
                steps=(PlanStep(kind="tool", name="getOrderStatus", inputs={"order_id": order_id}),),
                reason="Order question with an order id.",
                order_id=order_id,
            )

        return Plan(
            route="product_info",
            steps=(
                PlanStep(kind="retrieval", name="products"),
                PlanStep(kind="llm", name="answer"),
            ),
            reason="Defaulting to product Q&A.",
            order_id=None,
        )
