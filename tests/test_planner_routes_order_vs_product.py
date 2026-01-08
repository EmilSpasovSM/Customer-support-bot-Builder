from src.agent.planner import Planner


def test_planner_routes_order_vs_product() -> None:
    p = Planner()

    plan = p.plan("What is the status of my order A1234?")
    assert plan.route == "order_status"
    assert plan.order_id == "A1234"

    plan2 = p.plan("Tell me about the Aurora headset")
    assert plan2.route == "product_info"

    plan3 = p.plan("what is the status of my order")
    assert plan3.route == "clarify"
    assert plan3.order_id is None
