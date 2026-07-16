from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.vehicle import Vehicle
from backend.models.driver import Driver
from backend.models.shipment import Shipment, SHIPMENT_STATUSES
from backend.models.gps_log import GPSLog
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action

transport_bp = Blueprint("transport", __name__)


# ---- Vehicles ----
@transport_bp.get("/vehicles")
@any_authenticated
def list_vehicles():
    return jsonify([v.to_dict() for v in Vehicle.query.all()]), 200


@transport_bp.post("/vehicles")
@roles_required("admin", "transport_operator")
def create_vehicle():
    data = request.get_json(force=True) or {}
    if not data.get("registration_number"):
        return jsonify({"error": "registration_number is required"}), 400
    vehicle = Vehicle(
        registration_number=data["registration_number"],
        vehicle_type=data.get("vehicle_type"), capacity=data.get("capacity"),
    )
    db.session.add(vehicle)
    db.session.commit()
    log_action("CREATE_VEHICLE", "Vehicle", vehicle.id, vehicle.registration_number)
    return jsonify(vehicle.to_dict()), 201


# ---- Drivers ----
@transport_bp.get("/drivers")
@any_authenticated
def list_drivers():
    return jsonify([d.to_dict() for d in Driver.query.all()]), 200


@transport_bp.post("/drivers")
@roles_required("admin", "transport_operator")
def create_driver():
    data = request.get_json(force=True) or {}
    required = ["full_name", "license_number"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400
    driver = Driver(
        full_name=data["full_name"], license_number=data["license_number"],
        phone=data.get("phone"), vehicle_id=data.get("vehicle_id"),
    )
    db.session.add(driver)
    db.session.commit()
    log_action("CREATE_DRIVER", "Driver", driver.id, driver.full_name)
    return jsonify(driver.to_dict()), 201


# ---- Shipments ----
@transport_bp.get("/shipments")
@any_authenticated
def list_shipments():
    status = request.args.get("status")
    query = Shipment.query
    if status:
        query = query.filter_by(status=status)
    shipments = query.order_by(Shipment.created_at.desc()).all()
    return jsonify([s.to_dict() for s in shipments]), 200


@transport_bp.post("/shipments")
@roles_required("admin", "transport_operator", "warehouse_manager")
def create_shipment():
    data = request.get_json(force=True) or {}
    required = ["batch_id", "origin", "destination"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    shipment = Shipment(
        batch_id=data["batch_id"], vehicle_id=data.get("vehicle_id"),
        driver_id=data.get("driver_id"), origin=data["origin"],
        destination=data["destination"],
    )
    db.session.add(shipment)
    db.session.commit()
    log_action("CREATE_SHIPMENT", "Shipment", shipment.id, shipment.tracking_code)
    return jsonify(shipment.to_dict()), 201


@transport_bp.put("/shipments/<int:shipment_id>/status")
@roles_required("admin", "transport_operator")
def update_shipment_status(shipment_id):
    shipment = Shipment.query.get_or_404(shipment_id)
    data = request.get_json(force=True) or {}
    new_status = data.get("status")
    if new_status not in SHIPMENT_STATUSES:
        return jsonify({"error": f"status must be one of {SHIPMENT_STATUSES}"}), 400

    shipment.status = new_status
    if new_status == "picked_up":
        shipment.dispatched_at = datetime.now(timezone.utc)
    elif new_status == "delivered":
        shipment.delivered_at = datetime.now(timezone.utc)
    db.session.commit()
    log_action("UPDATE_SHIPMENT_STATUS", "Shipment", shipment.id, new_status)
    return jsonify(shipment.to_dict()), 200


# ---- GPS tracking ----
@transport_bp.get("/shipments/<int:shipment_id>/gps")
@any_authenticated
def get_gps_logs(shipment_id):
    logs = GPSLog.query.filter_by(shipment_id=shipment_id).order_by(GPSLog.recorded_at.desc()).all()
    return jsonify([g.to_dict() for g in logs]), 200


@transport_bp.post("/shipments/<int:shipment_id>/gps")
@roles_required("admin", "transport_operator")
def add_gps_log(shipment_id):
    data = request.get_json(force=True) or {}
    required = ["latitude", "longitude"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    log = GPSLog(
        shipment_id=shipment_id, latitude=data["latitude"],
        longitude=data["longitude"], speed_kmph=data.get("speed_kmph"),
    )
    db.session.add(log)
    db.session.commit()
    return jsonify(log.to_dict()), 201
