from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from src.retrieval.products_local import Product, format_retrieval_context, keyword_retrieve, load_products


@dataclass(frozen=True)
class RetrievalContext:
    results: list[dict[str, Any]]

    @property
    def product_ids(self) -> list[str]:
        return [str(r.get("id", "")) for r in self.results if r.get("id")]

    def as_text(self) -> str:
        return format_retrieval_context(self.results)


class ProductCatalog:
    def __init__(self, products_json_path: str | Path) -> None:
        self._path = Path(products_json_path)
        self._products: list[Product] | None = None

    def load(self) -> list[Product]:
        if self._products is None:
            self._products = load_products(self._path)
        return self._products

    def retrieve(self, query: str, *, k: int = 3) -> RetrievalContext:
        products = self.load()
        results = keyword_retrieve(query, products, k=k)
        return RetrievalContext(results=results)


def build_product_prompt_context(retrieval: RetrievalContext) -> str:
    """Convert retrieval results to a prompt-ready context blob."""
    return retrieval.as_text()
