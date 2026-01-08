from src.agent.context_builder import ContextBuilder
from src.context_builder import ProductCatalog


def test_context_builder_retrieves_expected_product() -> None:
    catalog = ProductCatalog("data/products.json")
    cb = ContextBuilder(catalog=catalog, top_k=3)

    plan = type("P", (), {"route": "product_info"})()  # minimal duck-typed Plan
    retrieval = cb.build(user_text="Headphones X100", plan=plan)

    assert retrieval is not None
    assert len(retrieval.product_ids) > 0
    assert any("headphones-x100" == pid for pid in retrieval.product_ids)
