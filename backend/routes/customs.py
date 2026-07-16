from datetime import datetime, timezone
import uuid
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.customs_report import CustomsReport, CUSTOMS_STATUSES
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action
from flask_jwt_extended import get_jwt_identity

customs_bp = Blueprint("customs", __name__)


@customs_bp.get("")
@any_authenticated
def list_customs_reports():
    status = request.args.get("status")
    query = CustomsReport.query
    if status:
        query = query.filter_by(status=status)
    reports = query.order_by(CustomsReport.inspected_at.desc()).all()
    return jsonify([r.to_dict() for r in reports]), 200


@customs_bp.post("")
@roles_required("admin", "customs_officer")
def create_customs_report():
    data = request.get_json(force=True) or {}
    if data.get("batch_id") is None:
        return jsonify({"error": "batch_id is required"}), 400

    report = CustomsReport(
        batch_id=data["batch_id"], inspector_id=get_jwt_identity(),
        inspection_notes=data.get("inspection_notes"),
    )
    db.session.add(report)
    db.session.commit()
    log_action("CREATE_CUSTOMS_REPORT", "CustomsReport", report.id)
    return jsonify(report.to_dict()), 201


@customs_bp.put("/<int:report_id>/status")
@roles_required("admin", "customs_officer")
def update_customs_status(report_id):
    report = CustomsReport.query.get_or_404(report_id)
    data = request.get_json(force=True) or {}
    new_status = data.get("status")
    if new_status not in CUSTOMS_STATUSES:
        return jsonify({"error": f"status must be one of {CUSTOMS_STATUSES}"}), 400

    report.status = new_status
    if new_status == "cleared":
        report.cleared_at = datetime.now(timezone.utc)
        report.clearance_number = report.clearance_number or f"CLR-{uuid.uuid4().hex[:8].upper()}"
    db.session.commit()
    log_action("UPDATE_CUSTOMS_STATUS", "CustomsReport", report.id, new_status)
    return jsonify(report.to_dict()), 200
