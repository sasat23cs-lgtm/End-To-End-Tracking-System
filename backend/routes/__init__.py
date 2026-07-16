"""
Registers every Flask blueprint on the app. Called once from
app.py's create_app().
"""


def register_blueprints(app):
    from .auth import auth_bp
    from .chemicals import chemicals_bp
    from .batches import batches_bp
    from .warehouse import warehouse_bp
    from .transport import transport_bp
    from .customs import customs_bp
    from .export import export_bp
    from .sensors import sensors_bp
    from .alerts import alerts_bp
    from .dashboard import dashboard_bp
    from .reports import reports_bp
    from .views import views_bp

    app.register_blueprint(views_bp)  # server-rendered pages (no /api prefix)

    api_blueprints = [
        (auth_bp, "/api/auth"),
        (chemicals_bp, "/api/chemicals"),
        (batches_bp, "/api/batches"),
        (warehouse_bp, "/api/warehouse"),
        (transport_bp, "/api/transport"),
        (customs_bp, "/api/customs"),
        (export_bp, "/api/export"),
        (sensors_bp, "/api/sensors"),
        (alerts_bp, "/api/alerts"),
        (dashboard_bp, "/api/dashboard"),
        (reports_bp, "/api/reports"),
    ]
    for bp, prefix in api_blueprints:
        app.register_blueprint(bp, url_prefix=prefix)
