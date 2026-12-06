"""API - user registration, login token, and authenticated profile (spec 3.5)."""
import pytest

from conftest import new_email, register_user, strong_password

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_empty_body_returns_422_with_field_errors(api):
    """Goal: verify server-side validation on user registration.
    Precondition: none.
    Expected: status 422 with validation error entries for 'email' and 'password'."""
    response = api.post("/users/register", data={})
    assert response.status == 422, response.text()
    errors = response.json()
    assert "email" in errors and "password" in errors, errors


def test_register_response_does_not_expose_password(api):
    """Goal: ensure user registration response never leaks the password field.
    Precondition: a fresh unique email and strong password.
    Expected: status 201 and no 'password' key in the JSON response."""
    response = register_user(api, new_email(), strong_password())
    assert response.status == 201, response.text()
    body = response.json()
    assert "password" not in body, f"the response returns the password field: {body.get('password')!r}"


def test_login_with_own_account_returns_bearer_token(api, test_user):
    """Goal: POST /users/login gives a token to a registered user.
    Precondition: the group's own account (fixture test_user).
    Expected: 200, token_type 'bearer' and a non-empty access_token."""
    response = api.post("/users/login", data={"email": test_user["email"], "password": test_user["password"]})
    assert response.status == 200, response.text()
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]


def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: verify bearer token grants access to the authenticated user's profile.
    Precondition: user registered by test_user fixture and logged in via auth_headers.
    Expected: status 200 and profile email matches test_user['email']."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200, response.text()
    assert response.json()["email"] == test_user["email"]
