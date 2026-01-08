from __future__ import annotations

import os
from dataclasses import dataclass

from openai import OpenAI

from src.agent.context_builder import ContextBuilder
from src.agent.executor import Executor
from src.agent.planner import Planner
from src.agent.reporter import Reporter
from src.agent.types import AgentOutput, AgentState, DebugInfo
from src.context_builder import ProductCatalog
from src.llm_client import build_openai_client, load_llm_config


def _debug_enabled() -> bool:
    return os.getenv("DEBUG", "").strip() in {"1", "true", "True", "yes", "YES"}


@dataclass
class RunManager:
    planner: Planner
    context_builder: ContextBuilder
    executor: Executor
    reporter: Reporter
    debug: bool = False

    def run_turn(self, user_text: str) -> AgentOutput:
        state = AgentState(user_text=user_text)
        dbg = DebugInfo() if self.debug else None

        plan = self.planner.plan(user_text)
        state.plan = plan
        if dbg:
            dbg.route = plan.route
            dbg.extracted_order_id = plan.order_id
            print(f"[DEBUG] route={plan.route} reason={plan.reason}")
            if plan.order_id:
                print(f"[DEBUG] extracted_order_id={plan.order_id}")

        retrieval = self.context_builder.build(user_text=user_text, plan=plan)
        state.retrieval = retrieval
        if dbg and retrieval:
            dbg.retrieval_product_ids = retrieval.product_ids
            print(f"[DEBUG] retrieval_hits={retrieval.product_ids}")

        llm_answer, tool_call, tool_result, model_call = self.executor.run(
            user_text=user_text,
            plan=plan,
            retrieval_context=retrieval.context_text if retrieval else None,
        )
        state.llm_answer = llm_answer
        state.tool_call = tool_call
        state.tool_result = tool_result

        if dbg and tool_call:
            print(f"[DEBUG] tool_call={tool_call.name} args={tool_call.args}")
        if dbg and tool_result:
            dbg.tool_result_ok = tool_result.ok
            dbg.tool_result_payload_keys = sorted(list(tool_result.payload.keys()))
            print(f"[DEBUG] tool_result.ok={tool_result.ok} keys={dbg.tool_result_payload_keys}")
        if dbg and model_call:
            dbg.model_call = model_call
            print(
                "[DEBUG] model_call="
                f"provider={model_call.provider} base_url={model_call.base_url} model={model_call.model} "
                f"system_chars={model_call.system_chars} user_chars={model_call.user_chars}"
            )

        out = self.reporter.render(
            user_text=user_text,
            plan=plan,
            retrieval=retrieval,
            llm_answer=llm_answer,
            tool_call=tool_call,
            tool_result=tool_result,
            debug=dbg,
        )
        state.final_text = out.text
        return out


def build_run_manager(*, products_path: str = "data/products.json") -> RunManager:
    debug = _debug_enabled()

    llm_cfg = load_llm_config()
    client = build_openai_client(llm_cfg)

    # `ProductCatalog` takes `products_json_path` (not `products_path`).
    catalog = ProductCatalog(products_json_path=products_path)

    planner = Planner()
    context_builder = ContextBuilder(catalog=catalog)
    executor = Executor(llm_client=client, model=llm_cfg.model, base_url=llm_cfg.base_url)
    reporter = Reporter()

    return RunManager(
        planner=planner,
        context_builder=context_builder,
        executor=executor,
        reporter=reporter,
        debug=debug,
    )
