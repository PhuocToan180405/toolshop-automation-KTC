# Toolshop Test Automation (Playwright Python + Pytest)

![CI](https://github.com/PhuocToan180405/toolshop-automation-KTC/actions/workflows/ci.yml/badge.svg)

Bộ kiểm thử tự động cho ứng dụng Practice Software Testing - Toolshop, sử dụng **Playwright Python**, **Pytest**, **Page Object Model**, **APIRequestContext**, **Route/Mocking**, **pytest-bdd** và **GitHub Actions** (3 trình duyệt + regression trên bản BUGGY).

## 1. Phân công công việc

| Thành viên | Tài khoản GitHub | Phần phụ trách |
|---|---|---|
| Phước Toàn | `@PhuocToan180405` | PR #1 (Bước 2–3): Khung dự án, cập nhật `pages/home_page.py`, bộ test giao diện UI (6 nhóm, thanh trượt, tải tệp, tab mới, `storage_state`) |
| Phạm Duy Kha | `@duyvku0201` | PR #2 (Bước 4–7): Bộ test API (`tests/api/`), Route/Mocking (`test_network.py`), BDD (`tests/bdd/`), `pytest.ini` |
| Trần Hữu Hoàng Châu | `@tranhuuhoangchau123-arch` | PR #3 (Bước 9–11): CI job `buggy`, báo cáo lỗi `docs/BUG_REPORT.md` + ảnh bằng chứng, `README.md` & ảnh CI/Trace Viewer |

## 2. Hướng dẫn cài đặt và chạy

### Cài đặt môi trường

**Windows (PowerShell):**
```powershell
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

**macOS / Linux:**
```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### Chạy kiểm thử trên PROD (mặc định đọc từ `.env`)

```bash
# Chạy toàn bộ bộ test (song song 4 tiến trình)
pytest -n 4

# Chỉ chạy smoke tests
pytest -m smoke

# Chỉ chạy test API / UI / BDD
pytest -m api -v
pytest -m ui -n 4
pytest -m bdd -v
```

### Chạy Regression trên BUGGY (giữ nguyên code test, chỉ đổi biến môi trường)

**Windows (PowerShell):**
```powershell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

**macOS / Linux:**
```bash
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX=/#
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

### Cấu hình chạy song song và rerun

| Ở đâu | Cấu hình | Vì sao |
|---|---|---|
| Máy cá nhân | `pytest -n 4` | Nhanh gần gấp đôi chạy tuần tự. Không dùng `-n auto`: máy nhiều nhân mở quá nhiều trình duyệt vào site công khai dễ gặp `Page.goto: Timeout`. |
| CI, job `test` | `-n 2 --reruns 1` | GitHub runner có 2 nhân CPU. Chạy lại tối đa 1 lần để vượt nhiễu mạng tạm thời; đỏ cả 2 lần là lỗi thật. |
| CI, job `buggy` | `-n 2`, không rerun | Lỗi thật trên BUGGY không tự hết khi chạy lại, bỏ rerun giúp giảm thời gian CI. |

## 3. Bảng Test Case (32 hàm / 37 lượt chạy)

| ID | Chức năng | Mô tả | Các bước | Input data | Kết quả mong đợi |
|---|---|---|---|---|---|
| TC-UI-01 | Tìm kiếm | `test_search_keyword_shows_only_matching_products` | Mở trang chủ → tìm kiếm từ khóa | `"pliers"` | Caption chứa `"pliers"`, mọi tên sản phẩm chứa `"pliers"` |
| TC-UI-02 | Tìm kiếm | `test_search_unknown_keyword_shows_no_results_message` | Mở trang chủ → tìm từ khóa không tồn tại | `"zzz-no-such-tool"` | Hiện `"There are no products found."`, 0 thẻ sản phẩm |
| TC-UI-03 | Sắp xếp | `test_sort_by_price_orders_products` *(parametrize x2)* | Mở trang chủ → chọn sắp xếp theo giá | `"price,asc"`, `"price,desc"` | Danh sách giá trên trang 1 đúng thứ tự tăng/giảm |
| TC-UI-04 | Phân trang | `test_catalogue_larger_than_one_page_shows_next_page_button` | Kiểm `total > per_page` qua API → mở trang chủ | `page=1` | Hiện sản phẩm và nút chuyển trang kế (`pagination-next`) |
| TC-UI-05 | Bộ lọc | `test_filter_category_hammer_shows_only_hammers` | Mở trang chủ → tích danh mục Hammer | `"Hammer"` | Mọi sản phẩm hiện ra đều chứa `"hammer"` |
| TC-UI-06 | Thanh trượt giá | `test_price_slider_max_20_shows_only_products_up_to_20` | Mở trang chủ → nhấn `PageDown` 4 lần trên nút phải thanh trượt | `presses=4` (max `$20`) | Thanh trượt ghi `20`, mọi sản phẩm có giá `<= 20` |
| TC-UI-07 | Chi tiết sản phẩm | `test_product_add_quantity_three_updates_cart_badge` | Mở sản phẩm → đặt số lượng 3 → bấm Add to cart | `"Claw Hammer"`, `quantity=3` | Toast xác nhận thêm vào giỏ, badge giỏ hàng hiện `3` |
| TC-UI-08 | Chi tiết sản phẩm | `test_product_add_to_cart_shows_success_message` | Mở sản phẩm → bấm Add to cart | `"Combination Pliers"` | Toast hiện chính xác `"Product added to shopping cart."` |
| TC-UI-09 | Giỏ hàng | `test_cart_line_price_equals_unit_price_times_quantity` | Đọc đơn giá → thêm 2 cái → mở giỏ hàng | `"Combination Pliers"`, `quantity=2` | Tiền dòng = đơn giá × 2, tổng giỏ = tổng các dòng |
| TC-UI-10 | Giỏ hàng | `test_cart_continue_shopping_returns_to_product_list` | Thêm sản phẩm → chờ badge `1` → mở giỏ → bấm Continue Shopping | `"Hammer"` | Quay về trang chủ, lưới sản phẩm hiển thị lại |
| TC-UI-11 | Xác thực | `test_login_unknown_email_shows_invalid_credentials` | Mở trang Login → đăng nhập email không tồn tại | `"nobody-here@example.com"` | Báo `"Invalid email or password"`, URL giữ ở `/auth/login` |
| TC-UI-12 | Xác thực | `test_login_empty_form_shows_required_errors` | Mở trang Login → để trống → bấm Login | Email/Password rỗng | Hiện `"Email is required"` và `"Password is required"` |
| TC-UI-13 | Liên hệ | `test_contact_empty_form_shows_required_errors` | Mở trang Contact → để trống → bấm Send | Form rỗng | Báo lỗi gồm `"Subject is required"` và `"Message is required"` |
| TC-UI-14 | Liên hệ | `test_contact_without_subject_shows_subject_required` | Mở trang Contact → điền đủ trừ Subject → bấm Send | Họ tên, email, message hợp lệ, bỏ trống Subject | Báo đúng 1 lỗi `"Subject is required"` |
| TC-UI-15 | Tải tệp lên | `test_contact_attachment_with_content_is_rejected` | Điền hợp lệ form Contact → đính kèm tệp `.txt` có nội dung → Send | `note.txt` (`"not empty"`) | Báo đúng 1 lỗi `"File should be empty."` |
| TC-UI-16 | Tài khoản | `test_account_logged_in_user_sees_own_name` | Mở `/account` bằng `logged_in_page` (`storage_state`) | Tài khoản `test_user` | Tiêu đề `"My account"`, menu hiển thị `"QA Bot"` |
| TC-UI-17 | Điều hướng | `test_header_labels_are_spelled_correctly` | Mở trang chủ → kiểm tra nhãn Contact và Search | N/A | Link menu đọc `"Contact"`, nút tìm kiếm đọc `"Search"` |
| TC-UI-18 | Tab mới | `test_footer_github_link_opens_in_new_tab` | Mở trang chủ → bấm link GitHub ở footer | Link GitHub | Tab mới mở repo Toolshop trên GitHub, tab gốc vẫn giữ shop |
| TC-NET-01 | Route / Chặn ảnh | `test_home_without_images_still_lists_products` | Chặn mọi request ảnh qua `page.route` → mở trang chủ | Regex ảnh (`.png`, `.jpg`...) | Danh sách sản phẩm vẫn hiển thị, có ít nhất 1 ảnh bị chặn |
| TC-NET-02 | Route / Mock rỗng | `test_home_with_empty_product_list_shows_no_results` | Giả lập API `/products` trả danh sách rỗng → mở trang chủ | `EMPTY_PAGE` (200) | Hiện `"There are no products found."`, 0 sản phẩm |
| TC-NET-03 | Route / Mock 500 | `test_home_when_product_api_fails_page_stays_usable` | Giả lập API `/products` trả 500 → mở trang chủ | HTTP 500 `{}` | 0 sản phẩm, ô tìm kiếm vẫn nhập được |
| TC-API-01 | API Trạng thái | `test_status_endpoint_returns_toolshop` | Gọi `GET /status` | N/A | HTTP 200, `app_name == "Toolshop"` |
| TC-API-02 | API Sản phẩm | `test_products_first_page_has_pagination_and_product_shape` | Gọi `GET /products?page=1` | `page=1` | HTTP 200, đủ khóa phân trang, đúng kiểu `id`/`name`/`price > 0` |
| TC-API-03 | API Tìm kiếm | `test_search_api_returns_only_matching_names` *(JSON x4)* | Đọc `data/search_keywords.json` → gọi `GET /products/search` | `pliers`, `hammer`, `saw`, `wrench` | HTTP 200, có kết quả và mọi tên chứa từ khóa |
| TC-API-04 | API Lỗi 4xx | `test_protected_or_missing_resource_returns_4xx` *(parametrize x2)* | Gọi GET không token / tài nguyên không tồn tại | `/users/me`, `/products/does-not-exist` | Trả về đúng mã `401` và `404` |
| TC-API-05 | API Đăng ký | `test_register_empty_body_returns_422_with_field_errors` | Gọi `POST /users/register` với body rỗng | `{}` | HTTP 422, có lỗi cho `email` và `password` |
| TC-API-06 | API Đăng ký | `test_register_response_does_not_expose_password` | Gọi `POST /users/register` với tài khoản hợp lệ | `new_email()`, `strong_password()` | HTTP 201, JSON phản hồi không chứa khóa `password` |
| TC-API-07 | API Đăng nhập | `test_login_with_own_account_returns_bearer_token` | Gọi `POST /users/login` bằng tài khoản `test_user` | `test_user` | HTTP 200, `token_type == "bearer"`, có `access_token` |
| TC-API-08 | API Hồ sơ | `test_users_me_with_token_returns_own_profile` | Gọi `GET /users/me` kèm Bearer token | `auth_headers` | HTTP 200, `email` khớp `test_user["email"]` |
| TC-API-09 | API Giỏ hàng | `test_cart_add_product_quantity_two_is_stored` | Tạo giỏ (`POST /carts`) → thêm SP (`POST /carts/{id}`) → kiểm (`GET`) | Sản phẩm đầu tiên, `quantity=2` | Giỏ có đúng 1 dòng với `quantity=2` và đúng `product_id` |
| TC-BDD-01 | BDD Mua hàng | `Find a product by search and add it to the cart` *(Examples 1)* | Tìm `"pliers"` → mở `"Combination Pliers"` → thêm 2 → kiểm giỏ | `pliers`, `Combination Pliers`, `2` | Giỏ có đúng sản phẩm, tiền dòng = đơn giá × 2, tổng đúng |
| TC-BDD-02 | BDD Mua hàng | `Find a product by search and add it to the cart` *(Examples 2)* | Tìm `"hammer"` → mở `"Claw Hammer"` → thêm 3 → kiểm giỏ | `hammer`, `Claw Hammer`, `3` | Giỏ có đúng sản phẩm, tiền dòng = đơn giá × 3, tổng đúng |

## 4. Báo cáo lỗi Regression trên BUGGY

Xem chi tiết 9 lỗi thật (kèm ảnh chụp bằng chứng trong `docs/screenshots/BUG-001.png` – `BUG-009.png` và bảng phân loại 4 test đỏ thuộc nhóm khác môi trường) tại: **[docs/BUG_REPORT.md](docs/BUG_REPORT.md)**.

## 5. Ảnh CI và Trace Viewer

*(Sau khi mở PR #3 và CI chạy xong, chụp ảnh lưu thành `docs/screenshots/ci-green.png` và `docs/screenshots/trace-viewer.png`, rồi bỏ ghi chú này và thay bằng 2 dòng ảnh dưới đây:)*

<!--
### GitHub Actions CI (3 trình duyệt xanh + job BUGGY chạy regression)
![CI Green](docs/screenshots/ci-green.png)

### Playwright Trace Viewer (bằng chứng lỗi từ artifact report-buggy)
![Trace Viewer](docs/screenshots/trace-viewer.png)
-->

## 6. Sử dụng AI

| Test | Công cụ | AI viết gì | Sai ở đâu | Nhóm sửa thành | Commit |
|---|---|---|---|---|---|
| `test_contact_without_subject_shows_subject_required` | Antigravity | Bản nháp test kiểm tra bỏ trống trường Subject ở trang Contact | Viết trực tiếp locator (`page.get_by_test_id`, `page.locator`) trong file test thay vì dùng `ContactPage`; dùng `page.wait_for_timeout(1000)`; assertion lỏng chỉ kiểm `to_be_visible()`; thiếu docstring 3 ý (`Goal`, `Precondition`, `Expected`); bỏ qua `route_prefix` nên hỏng trên BUGGY | Chuyển sang dùng `ContactPage(page).open()` và các thuộc tính trong `pages/contact_page.py`, bỏ `wait_for_timeout`, siết assertion thành `expect(contact.errors).to_have_text(["Subject is required"])`, bổ sung đủ docstring 3 ý | `e2bb30b` (AI draft), `3dcf5ff` (sửa) |
