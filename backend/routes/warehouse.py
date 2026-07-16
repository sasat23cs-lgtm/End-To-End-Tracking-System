from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.warehouse import Warehouse
from backend.models.inventory import Inventory
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action

warehouse_bp = Blueprint("warehouse", __name__)


# ---- Warehouses ----
@warehouse_bp.get("")
@any_authenticated
def list_warehouses():
    return jsonify([w.to_dict() for w in Warehouse.query.order_by(Warehouse.name).all()]), 200


@warehouse_bp.post("")
@roles_required("admin", "warehouse_manager")
def create_warehouse():
    data = request.get_json(force=True) or {}
    if not data.get("name"):
        return jsonify({"error": "name is required"}), 400
    wh = Warehouse(
        name=data["name"], location=data.get("location"), city=data.get("city"),
        capacity=data.get("capacity"), manager_id=data.get("manager_id"),
        latitude=data.get("latitude"), longitude=data.get("longitude"),
    )
    db.session.add(wh)
    db.session.commit()
    log_action("CREATE_WAREHOUSE", "Warehouse", wh.id, wh.name)
    return jsonify(wh.to_dict()), 201


@warehouse_bp.put("/<int:warehouse_id>")
@roles_required("admin", "warehouse_manager")
def update_warehouse(warehouse_id):
    wh = Warehouse.query.get_or_404(warehouse_id)
    data = request.get_json(force=True) or {}
    for field in ["name", "location", "city", "capacity", "manager_id", "latitude", "longitude"]:
        if field in data:
            setattr(wh, field, data[field])
    db.session.commit()
    log_action("UPDATE_WAREHOUSE", "Warehouse", wh.id)
    return jsonify(wh.to_dict()), 200


# ---- Inventory / stock movement ----
@warehouse_bp.get("/inventory")
@any_authenticated
def list_inventory():
    warehouse_id = request.args.get("warehouse_id", type=int)
    query = Inventory.query
    if warehouse_id:
        query = query.filter_by(warehouse_id=warehouse_id)
    entries = query.order_by(Inventory.recorded_at.desc()).all()
    return jsonify([e.to_dict() for e in entries]), 200


@warehouse_bp.post("/inventory")
@roles_required("admin", "warehouse_manager")
def record_stock_movement():
    data = request.get_json(force=True) or {}
    required = ["warehouse_id", "batch_id", "quantity", "movement_type"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    entry = Inventory(
        warehouse_id=data["warehouse_id"], batch_id=data["batch_id"],
        quantity=data["quantity"], movement_type=data["movement_type"],
        remarks=data.get("remarks"),
    )
    db.session.add(entry)
    db.session.commit()
    log_action("STOCK_MOVEMENT", "Inventory", entry.id,
               f"{entry.movement_type} {entry.quantity} @ warehouse {entry.warehouse_id}")
    return jsonify(entry.to_dict()), 201
