from __future__ import annotations

from dataclasses import dataclass

from src.agent.types import Plan, Retrieval, RetrievalResult
from src.context_builder import ProductCatalog, RetrievalContext, build_product_prompt_context


@dataclass(frozen=True)
class ContextBuilder:
    """ContextBuilder: builds retrieval context for product questions."""

    catalog: ProductCatalog
    top_k: int = 4

    def build(self, *, user_text: str, plan: Plan) -> Retrieval | None:
        if plan.route != "product_info":
            return None

        retrieval_ctx: RetrievalContext = self.catalog.retrieve(user_text, k=self.top_k)

        results: list[RetrievalResult] = []
        for r in retrieval_ctx.results:
            product_id = str(r.get("id", ""))
            title = str(r.get("title", ""))
            score = float(r.get("score", 0.0))
            snippet = str(r.get("description", "")).strip()
            if len(snippet) > 160:
                snippet = snippet[:157].rstrip() + "..."

            if product_id:
                results.append(
                    RetrievalResult(
                        product_id=product_id,
                        score=score,
                        title=title,
                        snippet=snippet,
                    )
                )

        context_text = build_product_prompt_context(retrieval_ctx)
        return Retrieval(results=tuple(results), context_text=context_text)
