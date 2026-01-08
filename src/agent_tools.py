from __future__ import annotations

from typing import Any, Dict

from src.tools.order_status import getOrderStatus as _getOrderStatus


def call_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """Tool dispatcher.

    Note: this module is named `agent_tools.py` to avoid clashing with the
    existing `src/tools/` package directory.
    """

    if name == "getOrderStatus":
        order_id = str(args.get("order_id", ""))
        return _getOrderStatus(order_id)

    return {"ok": False, "error": "unknown_tool", "name": name}
