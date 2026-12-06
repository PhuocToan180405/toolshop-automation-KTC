"""API - status, product listing contract, search data-driven, and 4xx errors (spec 3.5)."""
import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]

KEYWORDS = json.loads((Path(__file__).parents[2] / "data" / "search_keywords.json").read_text(encoding="utf-8"))


@pytest.mark.smoke
def test_status_endpoint_returns_toolshop(api):
    """Goal: verify the API health endpoint responds.
    Precondition: none.
    Expected: status 200 and app_name equals 'Toolshop'."""
    response = api.get("/status")
    assert response.status == 200, response.text()
    assert response.json()["app_name"] == "Toolshop"


def test_products_first_page_has_pagination_and_product_shape(api):
    """Goal: verify GET /products contract and JSON field types without fixed counts.
    Precondition: none.
    Expected: pagination keys exist, 0 < len(data) <= per_page, and each item has id, name, price > 0."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, response.text()
    body = response.json()
    for key in ("current_page", "data", "per_page", "total", "last_page"):
        assert key in body, f"missing key {key}"
    assert 0 < len(body["data"]) <= body["per_page"]
    for product in body["data"]:
        assert isinstance(product["id"], (str, int))
        assert isinstance(product["name"], str) and product["name"].strip()
        assert isinstance(product["price"], (int, float)) and product["price"] > 0


@pytest.mark.parametrize("case", KEYWORDS, ids=[c["keyword"] for c in KEYWORDS])
def test_search_api_returns_only_matching_names(api, case):
    """Goal: verify GET /products/search filters products by keyword from external JSON data.
    Precondition: data/search_keywords.json contains search keywords.
    Expected: status 200, at least one result, and every product name contains the keyword."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, response.text()
    names = [p["name"] for p in response.json()["data"]]
    assert names, f"no results for {case['keyword']}"
    assert all(case["must_contain"] in n.lower() for n in names), names


@pytest.mark.parametrize("path, expected", [("/users/me", 401), ("/products/does-not-exist", 404)])
def test_protected_or_missing_resource_returns_4xx(api, path, expected):
    """Goal: verify 4xx error responses for unauthorized and non-existent endpoints.
    Precondition: unauthenticated APIRequestContext (no token).
    Expected: 401 for /users/me and 404 for /products/does-not-exist."""
    response = api.get(path)
    assert response.status == expected, response.text()
