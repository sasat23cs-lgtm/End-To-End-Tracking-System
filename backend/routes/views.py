"""
Server-rendered (Jinja2 + Bootstrap) pages. These are thin wrappers:
each dashboard template loads its data client-side via JS fetch() calls
against the JSON API blueprints registered under /api/*, using the
JWT stored in the httpOnly cookie set at login.
"""
from flask import Blueprint, render_template, redirect, url_for, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity, jwt_required
from flask_jwt_extended.exceptions import NoAuthorizationError
from backend.models.user import User

views_bp = Blueprint("views", __name__)

DASHBOARD_TEMPLATES = {
    "admin": "dashboards/admin.html",
    "manufacturer": "dashboards/manufacturer.html",
    "warehouse_manager": "dashboards/warehouse.html",
    "transport_operator": "dashboards/transport.html",
    "customs_officer": "dashboards/customs.html",
    "export_officer": "dashboards/export.html",
}


def _current_user_or_none():
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        if not identity:
            return None
        return User.query.get(identity)
    except NoAuthorizationError:
        return None


@views_bp.route("/")
def index():
    user = _current_user_or_none()
    if user:
        return redirect(url_for("views.dashboard"))
    return redirect(url_for("views.login_page"))


@views_bp.route("/login")
def login_page():
    if _current_user_or_none():
        return redirect(url_for("views.dashboard"))
    return render_template("login.html")


@views_bp.route("/dashboard")
def dashboard():
    user = _current_user_or_none()
    if not user:
        return redirect(url_for("views.login_page"))

    template = DASHBOARD_TEMPLATES.get(user.role.name, "dashboards/admin.html")
    return render_template(template, user=user)


@views_bp.route("/batches")
def batches_page():
    user = _current_user_or_none()
    if not user:
        return redirect(url_for("views.login_page"))
    return render_template("batches.html", user=user)


@views_bp.route("/track")
def track_page():
    """Public-ish traceability lookup page (still requires login)."""
    user = _current_user_or_none()
    if not user:
        return redirect(url_for("views.login_page"))
    return render_template("track.html", user=user)


@views_bp.route("/alerts-center")
def alerts_center_page():
    user = _current_user_or_none()
    if not user:
        return redirect(url_for("views.login_page"))
    return render_template("alerts.html", user=user)
