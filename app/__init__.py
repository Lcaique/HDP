import os

from flask import Flask, render_template

from config import Config
from .auth import auth_bp
from .extensions import csrf, db, login_manager
from .models import User
from .routes import main_bp


def create_app(config_object=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "info"

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_project_context():
        return {
            "project_title": "Heart Disease Prediction with Supervised Machine Learning Models",
            "demo_mode": app.config["DEMO_MODE"],
        }

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; object-src 'none'; base-uri 'self'; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        if response.content_type and response.content_type.startswith("text/html"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(403)
    def forbidden(_error):
        return (
            render_template(
                "error.html",
                code=403,
                title="Access denied",
                message="Your role does not permit this action.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Page not found",
                message="The requested page does not exist.",
            ),
            404,
        )

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return (
            render_template(
                "error.html",
                code=500,
                title="Unexpected error",
                message="The request could not be completed safely.",
            ),
            500,
        )

    with app.app_context():
        db.create_all()
        if app.config["DEMO_MODE"]:
            _seed_demo_users()
    return app


def _seed_demo_users():
    """Create the two presentation accounts when they do not exist."""
    demo_users = [
        (
            os.getenv("DEMO_ADMIN_EMAIL", "admin@machinelearning.com.au"),
            os.getenv("DEMO_ADMIN_PASSWORD", "Admin@2026"),
            "admin",
        ),
        (
            os.getenv("DEMO_CLINICIAN_EMAIL", "hdp@machinelearning.com.au"),
            os.getenv("DEMO_CLINICIAN_PASSWORD", "Hdpml@2026"),
            "clinician",
        ),
    ]

    changed = False

    for email, password, role in demo_users:
        if not User.query.filter_by(email=email.lower()).first():
            user = User(email=email.lower(), role=role)
            user.set_password(password)
            db.session.add(user)
            changed = True

    if changed:
        db.session.commit()
