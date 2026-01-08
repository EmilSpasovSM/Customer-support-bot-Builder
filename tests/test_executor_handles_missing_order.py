from openai import OpenAI

from src.agent.executor import Executor
from src.agent.types import Plan, PlanStep


def test_executor_handles_missing_order() -> None:
    # LLM client not used for order route; OK to pass dummy.
    dummy_client = OpenAI(api_key="x", base_url="http://localhost")

    ex = Executor(llm_client=dummy_client, model="dummy", base_url="http://localhost")

    plan = Plan(
        route="order_status",
        steps=(PlanStep(kind="tool", name="getOrderStatus", inputs={"order_id": "A9999"}),),
        reason="test",
        order_id="A9999",
    )

    llm_answer, tool_call, tool_result, model_call = ex.run(
        user_text="status of A9999", plan=plan, retrieval_context=None
    )

    assert llm_answer is None
    assert model_call is None
    assert tool_call is not None
    assert tool_result is not None
    assert tool_result.ok is False
