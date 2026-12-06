"""UI - network route interception and API mocking (spec 3.6)."""
import json
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import PRODUCT_LIST, HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

EMPTY_PAGE = {
    "current_page": 1,
    "data": [],
    "from": None,
    "last_page": 1,
    "per_page": 9,
    "to": None,
    "total": 0,
}


def test_home_without_images_still_lists_products(page):
    """Goal: verify the catalogue renders even when image resources are blocked.
    Precondition: route aborts image requests (.png, .jpg, .webp, .avif, .svg).
    Expected: product names remain visible and at least one image request was aborted."""
    blocked = []

    def block(route):
        blocked.append(route.request.url)
        route.abort()

    page.route(re.compile(r"\.(png|jpe?g|webp|avif|svg)(\?.*)?$"), block)
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    assert blocked, "no image request was blocked"


def test_home_with_empty_product_list_shows_no_results(page):
    """Goal: verify the UI renders an empty state when the product API returns no items.
    Precondition: product list request is fulfilled with EMPTY_PAGE.
    Expected: 'There are no products found.' is displayed and 0 product cards appear."""
    page.route(
        PRODUCT_LIST,
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(EMPTY_PAGE),
        ),
    )
    home = HomePage(page).open()
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


def test_home_when_product_api_fails_page_stays_usable(page):
    """Goal: verify the home page remains interactive when the product list API returns 500.
    Precondition: product list request is fulfilled with HTTP 500.
    Expected: search box stays editable and 0 product cards appear."""
    page.route(PRODUCT_LIST, lambda route: route.fulfill(status=500, body="{}"))
    home = HomePage(page).open()
    expect(home.search_box).to_be_editable()
    expect(home.product_names).to_have_count(0)
