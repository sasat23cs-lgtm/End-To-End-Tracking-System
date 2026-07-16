from flask import Blueprint, jsonify
from sqlalchemy import func
from backend.extensions import db
from backend.models.chemical_batch import ChemicalBatch
from backend.models.chemical import Chemical
from backend.models.warehouse import Warehouse
from backend.models.inventory import Inventory
from backend.models.shipment import Shipment
from backend.models.export_record import ExportRecord
from backend.models.alert import Alert
from backend.models.customs_report import CustomsReport
from backend.utils.decorators import any_authenticated

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/summary")
@any_authenticated
def summary():
    """High-level KPI numbers shown as cards on every dashboard."""
    return jsonify({
        "total_chemicals": Chemical.query.count(),
        "total_batches": ChemicalBatch.query.count(),
        "total_warehouses": Warehouse.query.count(),
        "active_shipments": Shipment.query.filter(
            Shipment.status.in_(["scheduled", "picked_up", "in_transit"])
        ).count(),
        "pending_customs": CustomsReport.query.filter_by(status="pending").count(),
        "pending_exports": ExportRecord.query.filter(
            ExportRecord.status.in_(["requested", "approved"])
        ).count(),
        "unresolved_alerts": Alert.query.filter_by(is_resolved=False).count(),
        "critical_alerts": Alert.query.filter_by(severity="critical", is_resolved=False).count(),
    }), 200


@dashboard_bp.get("/batch-status-breakdown")
@any_authenticated
def batch_status_breakdown():
    rows = db.session.query(ChemicalBatch.status, func.count(ChemicalBatch.id)) \
        .group_by(ChemicalBatch.status).all()
    return jsonify([{"status": s, "count": c} for s, c in rows]), 200


@dashboard_bp.get("/inventory-by-warehouse")
@any_authenticated
def inventory_by_warehouse():
    rows = db.session.query(
        Warehouse.name, func.coalesce(func.sum(Inventory.quantity), 0)
    ).outerjoin(Inventory, Inventory.warehouse_id == Warehouse.id) \
     .group_by(Warehouse.id).all()
    return jsonify([{"warehouse": name, "quantity": float(qty)} for name, qty in rows]), 200


@dashboard_bp.get("/shipment-status-breakdown")
@any_authenticated
def shipment_status_breakdown():
    rows = db.session.query(Shipment.status, func.count(Shipment.id)) \
        .group_by(Shipment.status).all()
    return jsonify([{"status": s, "count": c} for s, c in rows]), 200


@dashboard_bp.get("/export-by-country")
@any_authenticated
def export_by_country():
    rows = db.session.query(
        ExportRecord.destination_country, func.count(ExportRecord.id)
    ).group_by(ExportRecord.destination_country).all()
    return jsonify([{"country": country, "count": count} for country, count in rows]), 200


@dashboard_bp.get("/alert-trend")
@any_authenticated
def alert_trend():
    """Alerts grouped by severity - used for the 'risk analytics' chart."""
    rows = db.session.query(Alert.severity, func.count(Alert.id)).group_by(Alert.severity).all()
    return jsonify([{"severity": sev, "count": count} for sev, count in rows]), 200
