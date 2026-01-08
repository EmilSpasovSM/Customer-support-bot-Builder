from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Order:
    order_id: str
    status: str
    estimated_delivery: Optional[str]
    items: list[dict]


# Mock orders (>=5) with realistic-ish content
_ORDERS: dict[str, Order] = {
    "A1001": Order(
        order_id="A1001",
        status="processing",
        estimated_delivery=None,
        items=[
            {"sku": "headphones-x100", "name": "Auralis Headphones X100", "qty": 1},
        ],
    ),
    "A1002": Order(
        order_id="A1002",
        status="shipped",
        estimated_delivery="2026-01-11",
        items=[
            {"sku": "earbuds-e1-pro", "name": "Auralis Earbuds E1 Pro", "qty": 1},
            {"sku": "mic-m50", "name": "Auralis USB Microphone M50", "qty": 1},
        ],
    ),
    "A1003": Order(
        order_id="A1003",
        status="delivered",
        estimated_delivery="2026-01-03",
        items=[
            {"sku": "speaker-s2", "name": "Auralis Portable Speaker S2", "qty": 2},
        ],
    ),
    "A1004": Order(
        order_id="A1004",
        status="on_hold",
        estimated_delivery=None,
        items=[
            {"sku": "headphones-x100-pro", "name": "Auralis Headphones X100 Pro", "qty": 1},
        ],
    ),
    "A1005": Order(
        order_id="A1005",
        status="canceled",
        estimated_delivery=None,
        items=[
            {"sku": "earbuds-e1", "name": "Auralis Earbuds E1", "qty": 1},
        ],
    ),
}


def getOrderStatus(order_id: str) -> Dict[str, Any]:
    """Return an order status payload.

    This is intended to be called as an Assistants tool function.

    Args:
        order_id: The order identifier (e.g., "A1002").

    Returns:
        Dict payload including unknown-id handling.
    """
    now = datetime.now(timezone.utc).isoformat()
    order_id_clean = (order_id or "").strip()

    if not order_id_clean:
        return {
            "ok": False,
            "error": "missing_order_id",
            "message": "Order id is required.",
            "order_id": order_id,
            "timestamp": now,
        }

    order = _ORDERS.get(order_id_clean)
    if not order:
        return {
            "ok": False,
            "error": "not_found",
            "message": f"No order found for id '{order_id_clean}'.",
            "order_id": order_id_clean,
            "timestamp": now,
        }

    return {
        "ok": True,
        "order_id": order.order_id,
        "status": order.status,
        "estimated_delivery": order.estimated_delivery,
        "items": order.items,
        "timestamp": now,
    }
