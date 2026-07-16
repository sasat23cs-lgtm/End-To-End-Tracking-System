import os
from flask import Flask, jsonify
from backend.config import config_by_name
from backend.extensions import db, jwt, cors, csrf
from backend.middleware import register_middleware


def create_app(env=None):
    env = env or os.environ.get("FLASK_ENV", "development")

    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "static"),
    )
    app.config.from_object(config_by_name.get(env, config_by_name["development"]))

    # --- Extensions ---
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, supports_credentials=True)
    csrf.init_app(app)

    # JSON API blueprints are stateless/token-based -> exempt from the
    # Flask-WTF CSRF check (which is for server-rendered <form> posts).
    # They remain protected via the JWT cookie's own CSRF double-submit
    # token (JWT_COOKIE_CSRF_PROTECT) enforced by flask-jwt-extended.

    register_middleware(app)

    from backend.routes import register_blueprints
    register_blueprints(app)
    csrf.exempt(app.blueprints["auth"])
    csrf.exempt(app.blueprints["chemicals"])
    csrf.exempt(app.blueprints["batches"])
    csrf.exempt(app.blueprints["warehouse"])
    csrf.exempt(app.blueprints["transport"])
    csrf.exempt(app.blueprints["customs"])
    csrf.exempt(app.blueprints["export"])
    csrf.exempt(app.blueprints["sensors"])
    csrf.exempt(app.blueprints["alerts"])
    csrf.exempt(app.blueprints["dashboard"])
    csrf.exempt(app.blueprints["reports"])

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Forbidden"}), 403

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({"error": "Payload too large"}), 413

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception(e)
        return jsonify({"error": "Internal server error"}), 500

    with app.app_context():
        os.makedirs(os.path.join(os.path.dirname(__file__), "..", "instance"), exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    return app
