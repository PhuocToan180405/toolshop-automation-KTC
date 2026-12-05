"""UI - contact form validation, file upload, and logged-in account (spec 3.2, 3.4)."""
import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage

pytestmark = pytest.mark.ui

MESSAGE = "Automated test message from our group, long enough to pass the validation rule."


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


@pytest.mark.regression
def test_contact_without_subject_shows_subject_required(page):
    """Goal: the contact form requires a subject before submission.
    Precondition: guest user (not logged in) fills all other fields validly.
    Expected: exactly one validation error reading 'Subject is required'."""
    contact = ContactPage(page).open()
    contact.first_name.fill("QA")
    contact.last_name.fill("Bot")
    contact.email.fill("qa@example.com")
    contact.message.fill(MESSAGE)
    contact.submit()
    expect(contact.errors).to_have_text(["Subject is required"])


@pytest.mark.regression
def test_contact_attachment_with_content_is_rejected(page, tmp_path):
    """Goal: upload a file with the contact form; the rule 'only empty files' is enforced.
    Precondition: a .txt file that contains text, all other fields valid (subject 'Webmaster').
    Expected: exactly one error, 'File should be empty.'."""
    note = tmp_path / "note.txt"
    note.write_text("not empty")
    contact = ContactPage(page).open().fill_form("QA", "Bot", "qa@example.com", "webmaster", MESSAGE)
    contact.attach(note).submit()
    expect(contact.errors).to_have_text(["File should be empty."])


@pytest.mark.regression
def test_account_logged_in_user_sees_own_name(logged_in_page):
    """Goal: reuse a saved login (storage_state, fixture auth_state in conftest.py).
    Precondition: the group's own account, logged in once per session.
    Expected: the account page opens with title 'My account' and the menu shows 'QA Bot'."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")
