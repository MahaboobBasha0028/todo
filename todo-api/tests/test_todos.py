"""Tests for the Todo API endpoints."""

import json
import pytest
from app import create_app
from models import db, Todo


@pytest.fixture
def app():
    """Create a test app with an in-memory SQLite database."""
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client fixture."""
    return app.test_client()


@pytest.fixture
def sample_todo(app):
    """Seed a single todo in the database and return its id."""
    with app.app_context():
        todo = Todo(title="Test todo", description="A sample task")
        db.session.add(todo)
        db.session.commit()
        # Keep the instance usable across tests by disabling expiry
        db.session.expire_on_commit = False
        todo_id = todo.id
        return todo_id


# ── GET /api/todos ───────────────────────────────────────────────────────────


class TestListTodos:
    def test_empty_list(self, client):
        resp = client.get("/api/todos")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["todos"] == []

    def test_returns_all_todos(self, client, sample_todo):
        resp = client.get("/api/todos")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["todos"]) == 1
        assert data["todos"][0]["title"] == "Test todo"

    def test_filter_by_completed(self, client, app, sample_todo):
        with app.app_context():
            todo = db.session.get(Todo, sample_todo)
            todo.completed = True
            db.session.commit()

        resp = client.get("/api/todos?completed=true")
        assert resp.status_code == 200
        assert len(resp.get_json()["todos"]) == 1

        resp = client.get("/api/todos?completed=false")
        assert resp.status_code == 200
        assert len(resp.get_json()["todos"]) == 0


# ── POST /api/todos ──────────────────────────────────────────────────────────


class TestCreateTodo:
    def test_creates_todo(self, client):
        resp = client.post(
            "/api/todos",
            data=json.dumps({"title": "New task"}),
            content_type="application/json",
        )
        assert resp.status_code == 201
        data = resp.get_json()["todo"]
        assert data["title"] == "New task"
        assert data["completed"] is False
        assert "id" in data

    def test_rejects_empty_body(self, client):
        resp = client.post(
            "/api/todos",
            data=json.dumps({}),
            content_type="application/json",
        )
        assert resp.status_code == 422

    def test_rejects_missing_title(self, client):
        resp = client.post(
            "/api/todos",
            data=json.dumps({"description": "no title"}),
            content_type="application/json",
        )
        assert resp.status_code == 422

    def test_rejects_empty_title(self, client):
        resp = client.post(
            "/api/todos",
            data=json.dumps({"title": ""}),
            content_type="application/json",
        )
        assert resp.status_code == 422

    def test_rejects_non_json(self, client):
        resp = client.post("/api/todos", data="not json", content_type="text/plain")
        assert resp.status_code == 400

    def test_optional_description(self, client):
        resp = client.post(
            "/api/todos",
            data=json.dumps({"title": "Minimal"}),
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert resp.get_json()["todo"]["description"] is None


# ── GET /api/todos/<id> ──────────────────────────────────────────────────────


class TestGetTodo:
    def test_returns_todo(self, client, sample_todo):
        resp = client.get(f"/api/todos/{sample_todo}")
        assert resp.status_code == 200
        assert resp.get_json()["todo"]["title"] == "Test todo"

    def test_404_for_missing(self, client):
        resp = client.get("/api/todos/999")
        assert resp.status_code == 404


# ── PUT /api/todos/<id> ──────────────────────────────────────────────────────


class TestUpdateTodo:
    def test_full_update(self, client, sample_todo):
        resp = client.put(
            f"/api/todos/{sample_todo}",
            data=json.dumps({"title": "Updated", "completed": True}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        data = resp.get_json()["todo"]
        assert data["title"] == "Updated"
        assert data["completed"] is True

    def test_404_for_missing(self, client):
        resp = client.put(
            "/api/todos/999",
            data=json.dumps({"title": "Nope"}),
            content_type="application/json",
        )
        assert resp.status_code == 404


# ── PATCH /api/todos/<id> ────────────────────────────────────────────────────


class TestPatchTodo:
    def test_partial_update_title(self, client, sample_todo):
        resp = client.patch(
            f"/api/todos/{sample_todo}",
            data=json.dumps({"title": "Patched"}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.get_json()["todo"]["title"] == "Patched"

    def test_partial_update_completed(self, client, sample_todo):
        resp = client.patch(
            f"/api/todos/{sample_todo}",
            data=json.dumps({"completed": True}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.get_json()["todo"]["completed"] is True

    def test_404_for_missing(self, client):
        resp = client.patch(
            "/api/todos/999",
            data=json.dumps({"title": "Nope"}),
            content_type="application/json",
        )
        assert resp.status_code == 404


# ── PATCH /api/todos/<id>/toggle ─────────────────────────────────────────────


class TestToggleTodo:
    def test_toggles_completed(self, client, sample_todo):
        # Initially False
        resp = client.patch(f"/api/todos/{sample_todo}/toggle")
        assert resp.status_code == 200
        assert resp.get_json()["todo"]["completed"] is True

        # Toggle back
        resp = client.patch(f"/api/todos/{sample_todo}/toggle")
        assert resp.status_code == 200
        assert resp.get_json()["todo"]["completed"] is False

    def test_404_for_missing(self, client):
        resp = client.patch("/api/todos/999/toggle")
        assert resp.status_code == 404


# ── DELETE /api/todos/<id> ───────────────────────────────────────────────────


class TestDeleteTodo:
    def test_deletes_todo(self, client, sample_todo):
        resp = client.delete(f"/api/todos/{sample_todo}")
        assert resp.status_code == 200
        assert "deleted" in resp.get_json()["message"]

        # Verify it's gone
        resp = client.get(f"/api/todos/{sample_todo}")
        assert resp.status_code == 404

    def test_404_for_missing(self, client):
        resp = client.delete("/api/todos/999")
        assert resp.status_code == 404