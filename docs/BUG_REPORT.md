# BUG_REPORT - Toolshop BUGGY

A defect counts when: green on PROD, red on BUGGY, evidence attached (trace or screenshot),
and you can say what was expected and what happened. Several red tests from one defect = one bug.

Run: `BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html`, 2026-12-05 (result: `16 failed, 19 passed, 1 error` on BUGGY; green on PROD).

| Code | Feature | Title | Severity | Detected by |
|---|---|---|---|---|
| BUG-001 | Product / Cart | Add-to-cart displays red error toast "Oeps, something went wrong." | High | `tests/ui/test_product.py::test_product_add_to_cart_shows_success_message` |
| BUG-002 | Cart | Cart line price displays `$00.00` instead of unit price x quantity | High | `tests/ui/test_cart.py::test_cart_line_price_equals_unit_price_times_quantity` |
| BUG-003 | Search | Empty search / empty product list does not show "There are no products found." | Medium | `tests/ui/test_search.py::test_search_unknown_keyword_shows_no_results_message` |
| BUG-004 | Authentication | Submitting empty login form shows "Invalid email or password" instead of required field errors | Medium | `tests/ui/test_auth.py::test_login_empty_form_shows_required_errors` |
| BUG-005 | Navigation | Header link "Contact" is misspelled as "Contakt" | Low | `tests/ui/test_navigation.py::test_header_labels_are_spelled_correctly` |
| BUG-006 | Filter / Slider | Price slider set to max `$20` still displays products priced above `$20` | High | `tests/ui/test_filter.py::test_price_slider_max_20_shows_only_products_up_to_20` |
| BUG-007 | Contact | Contact form rejects valid subject "webmaster" as "Subject is required" and skips attachment validation | High | `tests/ui/test_contact_account.py::test_contact_attachment_with_content_is_rejected` |
| BUG-008 | Search API | `GET /products/search?q=wrench` returns unrelated products | High | `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]` |
| BUG-009 | Users API | `POST /users/register` exposes the `password` field in the JSON response | Critical | `tests/api/test_users_api.py::test_register_response_does_not_expose_password` |

## BUG-001 - Add-to-cart displays red error toast "Oeps, something went wrong."

- **Feature:** Product / Cart
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open the home page and click "Combination Pliers".
  2. Click "Add to cart".
  3. Observe the notification toast at the top right.
- **Expected:** success toast displaying `"Product added to shopping cart."`.
- **Actual:** red error toast displaying `" Oeps, something went wrong. "` (`<ngb-toast role="alert" class="toast bg-danger text-light fade show">`), even though the cart badge increments to `1`.
- **Detected by:** `tests/ui/test_product.py::test_product_add_to_cart_shows_success_message`
- **Evidence:** `docs/screenshots/BUG-001.png` (captured from `trace.zip` immediately after clicking "Add to cart"), trace in artifact `report-buggy`
- **Notes:** `tests/ui/test_product.py::test_product_add_quantity_three_updates_cart_badge` fails for the same reason (`unexpected value " Oeps, something went wrong. "`). Counted once.

## BUG-002 - Cart line price displays `$00.00` instead of unit price x quantity

- **Feature:** Cart
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open "Combination Pliers" (unit price `$14.15`).
  2. Set quantity to `2` and click "Add to cart".
  3. Open the shopping cart.
- **Expected:** line price `$28.30` (`14.15 x 2`) and cart total `$28.30`.
- **Actual:** line price shows `$00.00` while cart total shows `$28.30` (test output: `AssertionError: unit 14.15, lines [0.0]`).
- **Detected by:** `tests/ui/test_cart.py::test_cart_line_price_equals_unit_price_times_quantity`
- **Evidence:** `docs/screenshots/BUG-002.png`, trace in artifact `report-buggy`
- **Notes:** both BDD scenarios (`tests/bdd/test_shopping_bdd.py::test_find_a_product_by_search_and_add_it_to_the_cart[pliers-Combination Pliers-2]` and `[hammer-Claw Hammer-3]`) fail for the same defect (`lines [0.0]`). Counted once.

## BUG-003 - Empty search / empty product list does not show "There are no products found."

- **Feature:** Search
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open the home page.
  2. Enter `"zzz-no-such-tool"` in the search box and submit.
  3. Observe the product grid area.
- **Expected:** element `data-test="no-results"` displays `"There are no products found."` with 0 product cards.
- **Actual:** `data-test="no-results"` is not rendered (`Actual value: None`, `Error: element(s) not found`); the product grid area is blank.
- **Detected by:** `tests/ui/test_search.py::test_search_unknown_keyword_shows_no_results_message`
- **Evidence:** `docs/screenshots/BUG-003.png`, trace in artifact `report-buggy`
- **Notes:** `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` fails for the same missing `no-results` message. Counted once.

## BUG-004 - Submitting empty login form shows "Invalid email or password" instead of required field errors

- **Feature:** Authentication
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open `/#/auth/login`.
  2. Leave both E-mail and Password empty.
  3. Click "Login".
- **Expected:** client-side validation errors `"Email is required"` (`data-test="email-error"`) and `"Password is required"` (`data-test="password-error"`).
- **Actual:** `data-test="email-error"` is not rendered (`Actual value: None`, `Error: element(s) not found`); instead the form displays `"Invalid email or password"`.
- **Detected by:** `tests/ui/test_auth.py::test_login_empty_form_shows_required_errors`
- **Evidence:** `docs/screenshots/BUG-004.png`, trace in artifact `report-buggy`
- **Notes:** none.

## BUG-005 - Header link "Contact" is misspelled as "Contakt"

- **Feature:** Navigation
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open the home page.
  2. Inspect the top navigation bar link `data-test="nav-contact"`.
- **Expected:** navigation link reads `"Contact"` (and search button reads `"Search"`).
- **Actual:** navigation link reads `"Contakt"` (test output: `Locator expected to have text 'Contact'`, `Actual value: Contakt`).
- **Detected by:** `tests/ui/test_navigation.py::test_header_labels_are_spelled_correctly`
- **Evidence:** `docs/screenshots/BUG-005.png`, trace in artifact `report-buggy`
- **Notes:** screenshot also shows related UI typos `"Sorth"` and `"Serch"` on the sidebar.

## BUG-006 - Price slider set to max `$20` still displays products priced above `$20`

- **Feature:** Filter / Price Slider
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open the home page (price slider defaults to `1 - 100`).
  2. Focus the right handle of the price slider and press `PageDown` 4 times so the range reads `1 - 20`.
  3. Inspect the prices of products shown in the grid.
- **Expected:** all displayed product prices are `<= 20`.
- **Actual:** slider reads `1 - 20` (`aria-valuenow="20"`), but products priced above `$20` remain visible, including `$48.41` (test output: `AssertionError: [14.15, 12.01, 48.41, 14.24, 9.17, 13.41, ...]`).
- **Detected by:** `tests/ui/test_filter.py::test_price_slider_max_20_shows_only_products_up_to_20`
- **Evidence:** `docs/screenshots/BUG-006.png`, trace in artifact `report-buggy`
- **Notes:** none.

## BUG-007 - Contact form rejects valid subject "webmaster" as "Subject is required" and skips attachment validation

- **Feature:** Contact
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Open `/#/contact`.
  2. Fill First name `"QA"`, Last name `"Bot"`, Email `"qa@example.com"`, select Subject `"webmaster"`, enter a valid Message (> 50 chars).
  3. Attach a non-empty `.txt` file (`note.txt` containing `"not empty"`) and click "Send".
- **Expected:** validation rejects the non-empty file with `"File should be empty."`.
- **Actual:** form displays `['Subject is required']` even though `"webmaster"` was selected, and does not show `"File should be empty."` (test output: `Locator expected to have text '['File should be empty.']'`, `Actual value: ['Subject is required']`).
- **Detected by:** `tests/ui/test_contact_account.py::test_contact_attachment_with_content_is_rejected`
- **Evidence:** `docs/screenshots/BUG-007.png`, trace in artifact `report-buggy`
- **Notes:** none.

## BUG-008 - `GET /products/search?q=wrench` returns unrelated products

- **Feature:** Search API
- **Environment:** https://api-with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Send `GET /products/search?q=wrench`.
  2. Inspect the `name` field of every item in `data`.
- **Expected:** status `200` and every returned product name contains `"wrench"`.
- **Actual:** returns unrelated items that do not contain `"wrench"` (test output: `AssertionError: ['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']`).
- **Detected by:** `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]`
- **Evidence:** `docs/screenshots/BUG-008.png`, trace in artifact `report-buggy`
- **Notes:** none.

## BUG-009 - `POST /users/register` exposes the `password` field in the JSON response

- **Feature:** Users API
- **Environment:** https://api-with-bugs.practicesoftwaretesting.com (green on PROD)
- **Steps to reproduce:**
  1. Send `POST /users/register` with a valid new user payload.
  2. Inspect the keys in the `201 Created` JSON response body.
- **Expected:** status `201` and no `"password"` key in the JSON body.
- **Actual:** response includes `"password"` with a hash string (test output: `AssertionError: the response returns the password field: '7c6a0d198e92667e8d26be6e93a3335494aaebb0bb3372314cd6381230446cd9'`).
- **Detected by:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`
- **Evidence:** `docs/screenshots/BUG-009.png`, trace in artifact `report-buggy`
- **Notes:** security defect exposing password hashes in API registration responses.

## Không tính (Khác môi trường / phiên bản cũ)

Các test đỏ dưới đây đã được phân loại vào nhóm **Khác môi trường** (mục 10.2) nên không tính vào số lỗi thật:

| Test đỏ | Kết quả trên BUGGY | Cột phân loại | Lý do |
|---|---|---|---|
| `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored` | `ERROR` (`404 {"message":"Resource not found"}` ở `POST /carts`) | Khác môi trường | Bản BUGGY không có API `/carts`. |
| `tests/ui/test_contact_account.py::test_account_logged_in_user_sees_own_name` | `FAILED` (chuyển về trang Login, không thấy `page-title`) | Khác môi trường | BUGGY lưu token ở `sessionStorage`, trong khi `storage_state` của Playwright chỉ lưu cookies và `localStorage`. |
| `tests/ui/test_cart.py::test_cart_continue_shopping_returns_to_product_list` | `FAILED` (`Timeout waiting for get_by_test_id("continue-shopping")`) | Khác môi trường | Trang giỏ hàng bản BUGGY không có nút "Continue Shopping" (chỉ có nút "Proceed to checkout"). |
| `tests/ui/test_search.py::test_catalogue_larger_than_one_page_shows_next_page_button` | `FAILED` (`get_by_test_id("pagination-next")` not found) | Khác môi trường | Aria snapshot cho thấy thanh phân trang (`page 1`, `page 2`, `page 3`, `Next page »`) vẫn hiển thị trên BUGGY nhưng không gắn thuộc tính `data-test="pagination-next"`. |
