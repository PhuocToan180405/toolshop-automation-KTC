"""API - cart creation and item persistence (spec 3.5)."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.fixture
def new_cart(api):
    response = api.post("/carts")
    assert response.status == 201, response.text()
    return response.json()["id"]


def test_cart_add_product_quantity_two_is_stored(api, new_cart):
    """Goal: verify POST /carts/{id} stores the chosen product and quantity.
    Precondition: a fresh cart (fixture new_cart) and the first product from GET /products.
    Expected: GET /carts/{id} returns 1 item with quantity 2 and matching product_id."""
    product = api.get("/products", params={"page": 1}).json()["data"][0]
    added = api.post(f"/carts/{new_cart}", data={"product_id": product["id"], "quantity": 2})
    assert added.ok, added.text()
    items = api.get(f"/carts/{new_cart}").json()["cart_items"]
    assert len(items) == 1
    assert items[0]["quantity"] == 2
    assert str(items[0]["product_id"]) == str(product["id"])
