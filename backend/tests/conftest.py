"""Shared pytest fixtures.

We mock out `process_task.delay` for the whole test session so creating a
task never enqueues real background work (which would sleep for 5–10s and
need a running Redis broker). The tests assert on the API + database state,
not on the worker itself.
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture(autouse=True)
def no_celery_dispatch(monkeypatch):
    """Replace Celery's .delay() with a no-op so tests stay fast & broker-free."""
    monkeypatch.setattr("tasks.views.process_task.delay", lambda *a, **k: None)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(email="alice@example.com", password="Sup3rSecret!")


@pytest.fixture
def auth_client(api_client, user):
    """An APIClient already authenticated as `user` via a JWT access token."""
    from rest_framework_simplejwt.tokens import RefreshToken

    access = RefreshToken.for_user(user).access_token
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return api_client
