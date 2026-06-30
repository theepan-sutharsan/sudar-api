from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy.exc import OperationalError, ProgrammingError

from app.config import Config
from app.extensions import db, jwt
from app.routes import register_blueprints

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    from app import models

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        from app.models.user_model import User
        user_id = jwt_data["sub"]
        user = User.query.get(int(user_id))
        return user

    @jwt.unauthorized_loader
    def unauthorized_callback(reason):
        return jsonify({"error": "Missing or invalid authorization token."}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({"error": "Invalid or expired token."}), 401

    register_blueprints(app)

    @app.errorhandler(OperationalError)
    def handle_operational_error(e):
        return jsonify({"error": "Database connection failed."}), 500

    @app.errorhandler(ProgrammingError)
    def handle_programming_error(e):
        return jsonify({"error": "Database error."}), 500

    @app.errorhandler(404)
    def handle_404(e):
        return jsonify({"error": "Not found."}), 404

    @app.errorhandler(405)
    def handle_405(e):
        return jsonify({"error": "Method not allowed."}), 405

    @app.route("/")
    def index():
        return jsonify({"message": "Skill Swap API running"})

    return app
