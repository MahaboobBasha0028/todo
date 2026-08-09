from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from marshmallow import fields, validate
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

db = SQLAlchemy()


class Todo(db.Model):
    """Todo model representing a single task."""

    __tablename__ = "todos"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self) -> dict:
        """Serialize the todo to a plain dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Todo {self.id}: {self.title!r}>"


class TodoSchema(SQLAlchemyAutoSchema):
    """Marshmallow schema for serialization/deserialization."""

    title = fields.String(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={"required": "Title is required."},
    )
    description = fields.String(load_default=None, allow_none=True)
    completed = fields.Boolean(load_default=False)

    class Meta:
        model = Todo
        load_instance = False
        include_relationships = False
        fields = ("id", "title", "description", "completed", "created_at", "updated_at")
        datetimeformat = "iso"