from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.chemical_batch import ChemicalBatch, BATCH_STATUSES
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action
from backend.utils.qr_generator import generate_qr_code
from flask_jwt_extended import get_jwt_identity

batches_bp = Blueprint("batches", __name__)


@batches_bp.get("")
@any_authenticated
def list_batches():
    status = request.args.get("status")
    query = ChemicalBatch.query
    if status:
        query = query.filter_by(status=status)
    batches = query.order_by(ChemicalBatch.produced_at.desc()).all()
    return jsonify([b.to_dict() for b in batches]), 200


@batches_bp.get("/<int:batch_id>")
@any_authenticated
def get_batch(batch_id):
    batch = ChemicalBatch.query.get_or_404(batch_id)
    return jsonify(batch.to_dict()), 200


@batches_bp.get("/track/<string:batch_code>")
@any_authenticated
def track_batch(batch_code):
    """Full traceability lookup by batch code (used by QR scanner)."""
    batch = ChemicalBatch.query.filter_by(batch_code=batch_code).first_or_404()
    data = batch.to_dict()
    data["inventory_history"] = [i.to_dict() for i in batch.inventory_entries]
    data["shipments"] = [s.to_dict() for s in batch.shipments]
    data["export_records"] = [e.to_dict() for e in batch.export_records]
    return jsonify(data), 200


@batches_bp.post("")
@roles_required("admin", "manufacturer")
def create_batch():
    data = request.get_json(force=True) or {}
    required = ["chemical_id", "factory_id", "quantity"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    batch = ChemicalBatch(
        chemical_id=data["chemical_id"], factory_id=data["factory_id"],
        quantity=data["quantity"], unit=data.get("unit", "kg"),
        rfid_tag=data.get("rfid_tag"), created_by_id=get_jwt_identity(),
    )
    db.session.add(batch)
    db.session.flush()  # get batch.id / batch_code before commit

    batch.qr_code_path = generate_qr_code(batch.batch_code)
    db.session.commit()

    log_action("CREATE_BATCH", "ChemicalBatch", batch.id, batch.batch_code)
    return jsonify(batch.to_dict()), 201


@batches_bp.put("/<int:batch_id>/status")
@roles_required("admin", "manufacturer", "warehouse_manager", "transport_operator",
                "customs_officer", "export_officer")
def update_batch_status(batch_id):
    batch = ChemicalBatch.query.get_or_404(batch_id)
    data = request.get_json(force=True) or {}
    new_status = data.get("status")
    if new_status not in BATCH_STATUSES:
        return jsonify({"error": f"status must be one of {BATCH_STATUSES}"}), 400

    old_status = batch.status
    batch.status = new_status
    db.session.commit()
    log_action("UPDATE_BATCH_STATUS", "ChemicalBatch", batch.id, f"{old_status} -> {new_status}")
    return jsonify(batch.to_dict()), 200


@batches_bp.delete("/<int:batch_id>")
@roles_required("admin")
def delete_batch(batch_id):
    batch = ChemicalBatch.query.get_or_404(batch_id)
    db.session.delete(batch)
    db.session.commit()
    log_action("DELETE_BATCH", "ChemicalBatch", batch_id)
    return jsonify({"message": "Batch deleted"}), 200
