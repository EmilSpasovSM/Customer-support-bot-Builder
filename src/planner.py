from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Plan:
    """Routing decision for a single user turn."""

    route: str  # "order_status" | "product_info" | "clarify"
    order_id: Optional[str] = None
    reason: str = ""


_ORDER_ID_RE = re.compile(r"\b[Aa]\d{4,}\b")


def extract_order_id(text: str) -> Optional[str]:
    m = _ORDER_ID_RE.search(text or "")
    if not m:
        return None
    return m.group(0).upper()


def decide_route(user_text: str) -> Plan:
    """Decide which route to take.

    Heuristics first (fast, deterministic):
    - if message looks like an order question -> order_status
      - but if missing order_id -> clarify
    - otherwise -> product_info
    """

    text = (user_text or "").strip()
    lowered = text.lower()

    order_keywords = {
        "order",
        "shipping",
        "shipment",
        "deliver",
        "delivery",
        "tracking",
        "status",
        "where is",
    }

    looks_like_order = any(k in lowered for k in order_keywords) or bool(
        _ORDER_ID_RE.search(text)
    )

    if looks_like_order:
        order_id = extract_order_id(text)
        if not order_id:
            return Plan(
                route="clarify",
                order_id=None,
                reason="order_question_missing_order_id",
            )
        return Plan(route="order_status", order_id=order_id, reason="order_question")

    return Plan(route="product_info", order_id=None, reason="default_product_question")
