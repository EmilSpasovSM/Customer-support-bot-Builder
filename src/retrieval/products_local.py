from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    model: str
    category: str
    price_usd: float
    summary: str
    features: list[str]
    tags: list[str]


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z0-9]+", (text or "").lower())
    return set(t for t in tokens if len(t) >= 2)


def load_products(products_json_path: str | Path) -> list[Product]:
    p = Path(products_json_path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    products: list[Product] = []
    for item in raw:
        products.append(
            Product(
                id=str(item.get("id", "")),
                name=str(item.get("name", "")),
                model=str(item.get("model", "")),
                category=str(item.get("category", "")),
                price_usd=float(item.get("price_usd", 0.0)),
                summary=str(item.get("summary", "")),
                features=list(item.get("features", [])),
                tags=list(item.get("tags", [])),
            )
        )
    return products


def _product_text(p: Product) -> str:
    return "\n".join(
        [
            p.id,
            p.name,
            p.model,
            p.category,
            p.summary,
            " ".join(p.features),
            " ".join(p.tags),
        ]
    )


def keyword_retrieve(
    query: str,
    products: Iterable[Product],
    *,
    k: int = 3,
) -> list[dict[str, Any]]:
    """Simple local keyword match retrieval.

    Returns top-k results with a naive token overlap score.
    """
    q_tokens = _tokenize(query)
    scored: list[tuple[float, Product]] = []

    for p in products:
        p_tokens = _tokenize(_product_text(p))
        if not q_tokens:
            score = 0.0
        else:
            overlap = len(q_tokens & p_tokens)
            score = overlap / max(1, len(q_tokens))
        scored.append((score, p))

    scored.sort(key=lambda t: t[0], reverse=True)
    top = [(s, p) for (s, p) in scored if s > 0][:k]

    results: list[dict[str, Any]] = []
    for score, p in top:
        results.append(
            {
                "score": round(score, 3),
                "id": p.id,
                "name": p.name,
                "model": p.model,
                "category": p.category,
                "price_usd": p.price_usd,
                "summary": p.summary,
                "features": p.features,
                "tags": p.tags,
            }
        )
    return results


def format_retrieval_context(results: list[dict[str, Any]]) -> str:
    if not results:
        return "(no relevant products found in local catalog)"

    lines: list[str] = ["Local product catalog matches:"]
    for r in results:
        lines.append(
            f"- {r['name']} ({r['model']}) | ${r['price_usd']} | {r['summary']}"
        )
    return "\n".join(lines)
