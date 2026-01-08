from src.agent.reporter import Reporter
from src.agent.types import DebugInfo, Plan, PlanStep, ToolCall, ToolResult


def test_reporter_formats_output() -> None:
    r = Reporter()

    plan = Plan(
        route="order_status",
        steps=(PlanStep(kind="tool", name="getOrderStatus", inputs={"order_id": "A1234"}),),
        reason="test",
        order_id="A1234",
    )

    tool_call = ToolCall(name="getOrderStatus", args={"order_id": "A1234"})
    tool_result = ToolResult(
        ok=True,
        name="getOrderStatus",
        args={"order_id": "A1234"},
        payload={"ok": True, "status": "shipped", "estimated_delivery": "2026-01-10"},
    )

    out = r.render(
        user_text="status?",
        plan=plan,
        retrieval=None,
        llm_answer=None,
        tool_call=tool_call,
        tool_result=tool_result,
        debug=DebugInfo(route="order_status"),
    )

    assert out.route == "order_status"
    assert "Order A1234" in out.text
    assert "Estimated delivery" in out.text
    assert out.tool_call is not None
