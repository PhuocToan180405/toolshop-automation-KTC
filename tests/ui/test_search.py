"""UI - catalogue listing, search, sorting and pagination (spec 3.2)."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_search_keyword_shows_only_matching_products(page):
    """Goal: search filters the product grid by keyword.
    Precondition: none.
    Expected: search caption contains 'pliers' and every product name contains 'pliers'."""
    home = HomePage(page).open().search("pliers")
    expect(home.search_completed).to_be_visible()
    expect(home.search_caption).to_contain_text("pliers")
    names = home.product_names.all_inner_texts()
    assert names, "search returned no products"
    assert all("pliers" in n.lower() for n in names), names


@pytest.mark.regression
def test_search_unknown_keyword_shows_no_results_message(page):
    """Goal: empty search state informs the shopper.
    Precondition: none.
    Expected: the message 'There are no products found.' and zero product cards."""
    home = HomePage(page).open().search("zzz-no-such-tool")
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.regression
@pytest.mark.parametrize("order", ["price,asc", "price,desc"])
def test_sort_by_price_orders_products(page, order):
    """Goal: sorting orders the product grid by price.
    Precondition: none.
    Expected: prices on the first page are sorted in the chosen direction."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    home.sort_by(order)
    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert prices == sorted(prices, reverse=order.endswith("desc")), prices


@pytest.mark.regression
def test_catalogue_larger_than_one_page_shows_next_page_button(page, api):
    """Goal: catalogue pagination is available when products span multiple pages.
    Precondition: GET /products reports total > per_page.
    Expected: products are listed and the next-page pagination button is visible."""
    meta = api.get("/products", params={"page": 1}).json()
    assert meta["total"] > meta["per_page"], "precondition: catalogue fits on one page"
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    expect(home.pagination_next).to_be_visible()
