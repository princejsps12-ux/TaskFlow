"""Tests for task creation, listing, filtering, scoping, and stats."""
import pytest
from django.contrib.auth import get_user_model

from tasks.models import Task

User = get_user_model()

pytestmark = pytest.mark.django_db


def test_create_task_starts_pending(auth_client, user):
    resp = auth_client.post(
        "/api/tasks/",
        {"title": "Send welcome email", "description": "to new users", "task_type": "email"},
        format="json",
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Send welcome email"
    assert body["task_type"] == "email"
    assert body["status"] == "pending"
    assert body["completed_at"] is None

    task = Task.objects.get(id=body["id"])
    assert task.owner == user
    assert task.status == Task.Status.PENDING


def test_create_task_rejects_invalid_type(auth_client):
    resp = auth_client.post(
        "/api/tasks/",
        {"title": "Bad", "task_type": "not_a_type"},
        format="json",
    )
    assert resp.status_code == 400
    assert "task_type" in resp.json()


def test_list_returns_only_own_tasks(auth_client, user):
    other = User.objects.create_user(email="other@example.com", password="Pass1234!")
    Task.objects.create(owner=user, title="Mine", task_type="report")
    Task.objects.create(owner=other, title="Theirs", task_type="report")

    resp = auth_client.get("/api/tasks/")
    assert resp.status_code == 200
    titles = [t["title"] for t in resp.json()]
    assert titles == ["Mine"]


def test_list_filters_by_status_and_type(auth_client, user):
    Task.objects.create(owner=user, title="A", task_type="email", status=Task.Status.PENDING)
    Task.objects.create(owner=user, title="B", task_type="report", status=Task.Status.COMPLETED)
    Task.objects.create(owner=user, title="C", task_type="email", status=Task.Status.COMPLETED)

    by_status = auth_client.get("/api/tasks/?status=completed").json()
    assert {t["title"] for t in by_status} == {"B", "C"}

    by_type = auth_client.get("/api/tasks/?task_type=email").json()
    assert {t["title"] for t in by_type} == {"A", "C"}

    combined = auth_client.get("/api/tasks/?task_type=email&status=completed").json()
    assert {t["title"] for t in combined} == {"C"}


def test_retrieve_single_task(auth_client, user):
    task = Task.objects.create(owner=user, title="Detail", task_type="data_processing")
    resp = auth_client.get(f"/api/tasks/{task.id}/")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Detail"


def test_cannot_retrieve_another_users_task(auth_client):
    other = User.objects.create_user(email="x@example.com", password="Pass1234!")
    task = Task.objects.create(owner=other, title="Secret", task_type="report")
    resp = auth_client.get(f"/api/tasks/{task.id}/")
    assert resp.status_code == 404


def test_delete_task(auth_client, user):
    task = Task.objects.create(owner=user, title="Trash", task_type="report")
    resp = auth_client.delete(f"/api/tasks/{task.id}/")
    assert resp.status_code == 204
    assert not Task.objects.filter(id=task.id).exists()


def test_stats_returns_counts_for_user(auth_client, user):
    Task.objects.create(owner=user, title="1", task_type="email", status=Task.Status.PENDING)
    Task.objects.create(owner=user, title="2", task_type="email", status=Task.Status.PROCESSING)
    Task.objects.create(owner=user, title="3", task_type="email", status=Task.Status.COMPLETED)
    Task.objects.create(owner=user, title="4", task_type="email", status=Task.Status.COMPLETED)
    Task.objects.create(owner=user, title="5", task_type="email", status=Task.Status.FAILED)

    # A task belonging to another user must not leak into the counts.
    other = User.objects.create_user(email="z@example.com", password="Pass1234!")
    Task.objects.create(owner=other, title="nope", task_type="email", status=Task.Status.COMPLETED)

    resp = auth_client.get("/api/tasks/stats/")
    assert resp.status_code == 200
    assert resp.json() == {
        "total": 5,
        "pending": 1,
        "processing": 1,
        "completed": 2,
        "failed": 1,
    }
