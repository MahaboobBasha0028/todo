from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from models import Todo, TodoSchema, db

todo_bp = Blueprint("todos", __name__, url_prefix="/api/todos")
schema = TodoSchema()


# ─── Helpers ─────────────────────────────────────────────────────────────────


def _todo_not_found(todo_id: int) -> tuple:
    """Return a standard 404 response for a missing todo."""
    return jsonify({"error": f"Todo with id {todo_id} not found"}), 404


# ─── List & Create ───────────────────────────────────────────────────────────


@todo_bp.route("", methods=["GET"])
def list_todos():
    """GET /api/todos — return all todos, newest first."""
    completed = request.args.get("completed")

    query = Todo.query.order_by(Todo.created_at.desc())

    if completed is not None:
        is_completed = completed.lower() in ("true", "1", "yes")
        query = query.filter_by(completed=is_completed)

    todos = query.all()
    return jsonify({"todos": [schema.dump(t) for t in todos]}), 200


@todo_bp.route("", methods=["POST"])
def create_todo():
    """POST /api/todos — create a new todo."""
    json_data = request.get_json(silent=True)
    if json_data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    try:
        data = schema.load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 422

    todo = Todo(
        title=data["title"],
        description=data.get("description"),
        completed=data.get("completed", False),
    )
    db.session.add(todo)
    db.session.commit()

    return jsonify({"todo": schema.dump(todo)}), 201


# ─── Read, Update, Delete ────────────────────────────────────────────────────


@todo_bp.route("/<int:todo_id>", methods=["GET"])
def get_todo(todo_id: int):
    """GET /api/todos/<id> — return a single todo."""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return _todo_not_found(todo_id)

    return jsonify({"todo": schema.dump(todo)}), 200


@todo_bp.route("/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id: int):
    """PUT /api/todos/<id> — fully update a todo."""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return _todo_not_found(todo_id)

    json_data = request.get_json(silent=True)
    if json_data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    try:
        data = schema.load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 422

    todo.title = data["title"]
    todo.description = data.get("description")
    todo.completed = data.get("completed", False)
    db.session.commit()

    return jsonify({"todo": schema.dump(todo)}), 200


@todo_bp.route("/<int:todo_id>", methods=["PATCH"])
def patch_todo(todo_id: int):
    """PATCH /api/todos/<id> — partially update a todo."""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return _todo_not_found(todo_id)

    json_data = request.get_json(silent=True)
    if json_data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # Only update fields that were actually provided.
    if "title" in json_data:
        if not isinstance(json_data["title"], str) or len(json_data["title"]) < 1:
            return jsonify(
                {"error": "Validation failed", "details": {"title": ["Title must be a non-empty string."]}}
            ), 422
        todo.title = json_data["title"]

    if "description" in json_data:
        todo.description = json_data["description"]

    if "completed" in json_data:
        todo.completed = bool(json_data["completed"])

    db.session.commit()
    return jsonify({"todo": schema.dump(todo)}), 200


@todo_bp.route("/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id: int):
    """DELETE /api/todos/<id> — delete a todo."""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return _todo_not_found(todo_id)

    db.session.delete(todo)
    db.session.commit()

    return jsonify({"message": f"Todo {todo_id} deleted successfully"}), 200


# ─── Convenience ─────────────────────────────────────────────────────────────


@todo_bp.route("/<int:todo_id>/toggle", methods=["PATCH"])
def toggle_todo(todo_id: int):
    """PATCH /api/todos/<id>/toggle — flip the completed flag."""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return _todo_not_found(todo_id)

    todo.completed = not todo.completed
    db.session.commit()

    return jsonify({"todo": schema.dump(todo)}), 200