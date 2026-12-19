from __future__ import annotations

from flask import Flask, render_template, request

from config import Config
from app.database import db, seed_database
from app.security import generate_csrf_token, load_logged_in_user, validate_csrf


def create_app(config_class=Config) -> Flask:
    """Factory principale de l'application Flask KNOWLINK."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    db.init_app(app)

    @app.before_request
    def _before_request():
        load_logged_in_user()
        if request.method == "POST":
            validate_csrf()

    @app.context_processor
    def _inject_globals():
        return {"csrf_token": generate_csrf_token}

    from app.routes.admin import admin_bp
    from app.routes.auth import auth_bp
    from app.routes.mentor import mentor_bp
    from app.routes.public import public_bp
    from app.routes.recommendations import recommendations_bp
    from app.routes.student import student_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(mentor_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(recommendations_bp)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/error.html", code=403, message=str(e)), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/error.html", code=404, message="Page introuvable."), 404

    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING", False):
            seed_database()

    return app
