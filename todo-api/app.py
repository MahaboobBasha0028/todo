"""Flask Todo API — entry point.

Usage:
    flask run
    python app.py
"""

from flask import Flask, jsonify

from config import Config
from models import db
from routes.todo_routes import todo_bp


def create_app(config: object = Config) -> Flask:
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(todo_bp)

    # ── Global error handlers ────────────────────────────────────────────

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)