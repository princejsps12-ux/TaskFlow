"""Tests for signup, login, and authentication protection."""
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()

pytestmark = pytest.mark.django_db


def test_signup_creates_user_and_returns_tokens(api_client):
    resp = api_client.post(
        "/api/auth/signup/",
        {"email": "bob@example.com", "password": "Str0ngPass!"},
        format="json",
    )

    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "bob@example.com"
    assert "access" in body["tokens"]
    assert "refresh" in body["tokens"]
    assert User.objects.filter(email="bob@example.com").exists()


def test_signup_rejects_duplicate_email(api_client, user):
    resp = api_client.post(
        "/api/auth/signup/",
        {"email": user.email, "password": "An0therPass!"},
        format="json",
    )
    assert resp.status_code == 400
    assert "email" in resp.json()


def test_signup_rejects_weak_password(api_client):
    resp = api_client.post(
        "/api/auth/signup/",
        {"email": "weak@example.com", "password": "123"},
        format="json",
    )
    assert resp.status_code == 400
    assert "password" in resp.json()


def test_login_returns_access_and_refresh_tokens(api_client, user):
    resp = api_client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "Sup3rSecret!"},
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access" in body
    assert "refresh" in body


def test_login_with_wrong_password_fails(api_client, user):
    resp = api_client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "wrong-password"},
        format="json",
    )
    assert resp.status_code == 401


def test_refresh_returns_new_access_token(api_client, user):
    login = api_client.post(
        "/api/auth/login/",
        {"email": user.email, "password": "Sup3rSecret!"},
        format="json",
    ).json()

    resp = api_client.post(
        "/api/auth/refresh/",
        {"refresh": login["refresh"]},
        format="json",
    )
    assert resp.status_code == 200
    assert "access" in resp.json()


def test_tasks_require_authentication(api_client):
    """Unauthenticated requests to task routes must be rejected."""
    assert api_client.get("/api/tasks/").status_code == 401
    assert api_client.get("/api/tasks/stats/").status_code == 401
    assert api_client.post("/api/tasks/", {}, format="json").status_code == 401
