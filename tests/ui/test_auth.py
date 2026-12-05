"""UI - authentication and login validation (spec 3.2)."""
import re

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_login_unknown_email_shows_invalid_credentials(page):
    """Goal: invalid credentials are rejected without locking shared accounts.
    Precondition: an e-mail with no existing account.
    Expected: 'Invalid email or password' and the URL still ends with /auth/login."""
    login = LoginPage(page).open().login("nobody-here@example.com", "Wrong-Password-123")
    expect(login.error).to_contain_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login$"))


@pytest.mark.regression
def test_login_empty_form_shows_required_errors(page):
    """Goal: client-side validation blocks submitting an empty login form.
    Precondition: none.
    Expected: URL stays on /auth/login and errors read 'Email is required' and 'Password is required'."""
    login = LoginPage(page).open()
    login.submit_button.click()
    expect(page).to_have_url(re.compile(r"/auth/login$"))
    expect(login.email_error).to_have_text("Email is required")
    expect(login.password_error).to_have_text("Password is required")
