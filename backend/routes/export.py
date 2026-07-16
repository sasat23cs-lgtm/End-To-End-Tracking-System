from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.export_record import ExportRecord, EXPORT_STATUSES
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action
from flask_jwt_extended import get_jwt_identity

export_bp = Blueprint("export", __name__)


@export_bp.get("")
@any_authenticated
def list_export_records():
    status = request.args.get("status")
    query = ExportRecord.query
    if status:
        query = query.filter_by(status=status)
    records = query.order_by(ExportRecord.requested_at.desc()).all()
    return jsonify([r.to_dict() for r in records]), 200


@export_bp.post("")
@roles_required("admin", "export_officer")
def create_export_request():
    data = request.get_json(force=True) or {}
    required = ["batch_id", "destination_country"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    record = ExportRecord(
        batch_id=data["batch_id"], destination_country=data["destination_country"],
        consignee_name=data.get("consignee_name"), manifest_reference=data.get("manifest_reference"),
        requested_by_id=get_jwt_identity(),
    )
    db.session.add(record)
    db.session.commit()
    log_action("CREATE_EXPORT_REQUEST", "ExportRecord", record.id, record.export_code)
    return jsonify(record.to_dict()), 201


@export_bp.put("/<int:record_id>/status")
@roles_required("admin", "export_officer", "customs_officer")
def update_export_status(record_id):
    record = ExportRecord.query.get_or_404(record_id)
    data = request.get_json(force=True) or {}
    new_status = data.get("status")
    if new_status not in EXPORT_STATUSES:
        return jsonify({"error": f"status must be one of {EXPORT_STATUSES}"}), 400

    record.status = new_status
    now = datetime.now(timezone.utc)
    if new_status == "approved":
        record.approved_at = now
        record.approved_by_id = get_jwt_identity()
    elif new_status == "delivered":
        record.delivery_confirmed_at = now
    db.session.commit()
    log_action("UPDATE_EXPORT_STATUS", "ExportRecord", record.id, new_status)
    return jsonify(record.to_dict()), 200
