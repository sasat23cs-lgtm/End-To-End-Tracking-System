from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.alert import Alert
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action
from flask_jwt_extended import get_jwt_identity

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.get("")
@any_authenticated
def list_alerts():
    severity = request.args.get("severity")
    resolved = request.args.get("resolved")
    query = Alert.query
    if severity:
        query = query.filter_by(severity=severity)
    if resolved is not None:
        query = query.filter_by(is_resolved=resolved.lower() == "true")
    alerts = query.order_by(Alert.created_at.desc()).all()
    return jsonify([a.to_dict() for a in alerts]), 200


@alerts_bp.post("")
@roles_required("admin", "warehouse_manager", "transport_operator", "customs_officer")
def create_manual_alert():
    data = request.get_json(force=True) or {}
    required = ["title", "message"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    alert = Alert(
        title=data["title"], message=data["message"],
        severity=data.get("severity", "info"), source="manual",
        warehouse_id=data.get("warehouse_id"), shipment_id=data.get("shipment_id"),
    )
    db.session.add(alert)
    db.session.commit()
    log_action("CREATE_ALERT", "Alert", alert.id, alert.title)
    return jsonify(alert.to_dict()), 201


@alerts_bp.put("/<int:alert_id>/resolve")
@roles_required("admin", "warehouse_manager", "transport_operator", "customs_officer")
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.is_resolved = True
    alert.resolved_by_id = get_jwt_identity()
    alert.resolved_at = datetime.now(timezone.utc)
    db.session.commit()
    log_action("RESOLVE_ALERT", "Alert", alert.id)
    return jsonify(alert.to_dict()), 200
