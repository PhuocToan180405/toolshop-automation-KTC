"""UI - contact form validation, file upload, and logged-in account (spec 3.2, 3.4)."""
import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_contact_empty_form_shows_required_errors(page):
    """Goal: empty contact form reports required field validation errors.
    Precondition: guest user (not logged in).
    Expected: validation messages include 'Subject is required' and 'Message is required'."""
    contact = ContactPage(page).open().submit()
    expect(contact.errors.first).to_be_visible()
    messages = contact.errors.all_inner_texts()
    assert "Subject is required" in messages, messages
    assert "Message is required" in messages, messages
