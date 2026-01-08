from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class Report:
    text: str
    route: str = ""
    retrieved_product_ids: list[str] = None  # type: ignore[assignment]
    tool_call: Optional[dict[str, Any]] = None

    def __post_init__(self) -> None:
        # Avoid a shared default mutable list.
        if self.retrieved_product_ids is None:
            object.__setattr__(self, "retrieved_product_ids", [])


def report_clarify_order_id() -> Report:
    return Report(
        text=("I can help with that. What’s your order ID (e.g., A1002)?"),
        route="clarify",
        retrieved_product_ids=[],
        tool_call=None,
    )


def report_order_status(tool_payload: dict[str, Any]) -> Report:
    if not tool_payload.get("ok"):
        msg = tool_payload.get("message") or "I couldn’t look up that order right now."
        return Report(text=msg, route="order_status", retrieved_product_ids=[], tool_call=None)

    order_id = tool_payload.get("order_id", "")
    status = tool_payload.get("status", "unknown")
    eta = tool_payload.get("estimated_delivery")
    items = tool_payload.get("items") or []

    item_bits: list[str] = []
    for it in items:
        name = it.get("name") or it.get("sku") or "item"
        qty = it.get("qty")
        if qty is not None:
            item_bits.append(f"{qty}× {name}")
        else:
            item_bits.append(str(name))

    items_line = "; ".join(item_bits) if item_bits else "(items unavailable)"

    if eta:
        return Report(
            text=(
                f"Order {order_id} is currently **{status}**. Estimated delivery: **{eta}**. "
                f"Items: {items_line}."
            ),
            route="order_status",
            retrieved_product_ids=[],
            tool_call=None,
        )
    return Report(
        text=f"Order {order_id} is currently **{status}**. Items: {items_line}.",
        route="order_status",
        retrieved_product_ids=[],
        tool_call=None,
    )


def report_llm_answer(answer: str, *, retrieved_product_ids: list[str]) -> Report:
    cleaned = (answer or "").strip()
    return Report(
        text=cleaned or "(no response)",
        route="product_info",
        retrieved_product_ids=retrieved_product_ids,
        tool_call=None,
    )


def safe_debug_summary(*, base_url: str, model: str, route: str, product_ids: list[str], tool_call: Optional[dict[str, Any]]) -> str:
    bits = [
        f"[debug] base_url={base_url}",
        f"[debug] model={model}",
        f"[debug] route={route}",
        f"[debug] retrieved_product_ids={product_ids}",
    ]
    if tool_call is not None:
        bits.append(f"[debug] tool_call={tool_call}")
    return "\n".join(bits)
