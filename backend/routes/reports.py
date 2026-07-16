from flask import Blueprint, request, jsonify, Response
from backend.models.chemical_batch import ChemicalBatch
from backend.models.shipment import Shipment
from backend.models.export_record import ExportRecord
from backend.models.audit_log import AuditLog
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.pdf_export import build_table_pdf
from backend.utils.excel_export import build_excel

reports_bp = Blueprint("reports", __name__)

REPORT_SOURCES = {
    "batches": {
        "model": ChemicalBatch,
        "headers": ["Batch Code", "Chemical", "Factory", "Quantity", "Unit", "Status"],
        "row": lambda b: [b.batch_code, b.chemical.name if b.chemical else "", 
                          b.factory.name if b.factory else "", b.quantity, b.unit, b.status],
    },
    "shipments": {
        "model": Shipment,
        "headers": ["Tracking Code", "Origin", "Destination", "Status", "Dispatched", "Delivered"],
        "row": lambda s: [s.tracking_code, s.origin, s.destination, s.status,
                          s.dispatched_at.isoformat() if s.dispatched_at else "",
                          s.delivered_at.isoformat() if s.delivered_at else ""],
    },
    "exports": {
        "model": ExportRecord,
        "headers": ["Export Code", "Batch", "Destination", "Status", "Requested"],
        "row": lambda e: [e.export_code, e.batch.batch_code if e.batch else "",
                          e.destination_country, e.status,
                          e.requested_at.isoformat() if e.requested_at else ""],
    },
    "audit": {
        "model": AuditLog,
        "headers": ["Date", "User", "Action", "Entity", "Entity ID"],
        "row": lambda a: [a.created_at.isoformat() if a.created_at else "",
                          a.user.username if a.user else "system", a.action,
                          a.entity_type or "", a.entity_id or ""],
    },
}


@reports_bp.get("/audit-logs")
@roles_required("admin")
def audit_logs():
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(500).all()
    return jsonify([l.to_dict() for l in logs]), 200


@reports_bp.get("/export/pdf/<string:source>")
@any_authenticated
def export_pdf(source):
    cfg = REPORT_SOURCES.get(source)
    if not cfg:
        return jsonify({"error": f"Unknown report source. Choose from {list(REPORT_SOURCES)}"}), 400

    records = cfg["model"].query.all()
    rows = [cfg["row"](r) for r in records]
    pdf_bytes = build_table_pdf(f"{source.title()} Report", cfg["headers"], rows)

    return Response(
        pdf_bytes, mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={source}_report.pdf"},
    )


@reports_bp.get("/export/excel/<string:source>")
@any_authenticated
def export_excel(source):
    cfg = REPORT_SOURCES.get(source)
    if not cfg:
        return jsonify({"error": f"Unknown report source. Choose from {list(REPORT_SOURCES)}"}), 400

    records = cfg["model"].query.all()
    rows = [cfg["row"](r) for r in records]
    xlsx_bytes = build_excel(source, cfg["headers"], rows)

    return Response(
        xlsx_bytes,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={source}_report.xlsx"},
    )
