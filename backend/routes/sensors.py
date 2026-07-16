from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.sensor_reading import SensorReading, SENSOR_TYPES
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.alert_engine import evaluate_reading

sensors_bp = Blueprint("sensors", __name__)


@sensors_bp.get("")
@any_authenticated
def list_readings():
    sensor_type = request.args.get("type")
    warehouse_id = request.args.get("warehouse_id", type=int)
    shipment_id = request.args.get("shipment_id", type=int)
    limit = request.args.get("limit", default=100, type=int)

    query = SensorReading.query
    if sensor_type:
        query = query.filter_by(sensor_type=sensor_type)
    if warehouse_id:
        query = query.filter_by(warehouse_id=warehouse_id)
    if shipment_id:
        query = query.filter_by(shipment_id=shipment_id)

    readings = query.order_by(SensorReading.recorded_at.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in readings]), 200


@sensors_bp.post("")
@roles_required("admin", "warehouse_manager", "transport_operator")
def ingest_reading():
    """
    Endpoint the simulated/real sensor devices (see /sensors/simulator.py)
    POST readings to. Automatically runs the reading through the alert
    engine so out-of-range values raise Alerts immediately.
    """
    data = request.get_json(force=True) or {}
    if data.get("sensor_type") not in SENSOR_TYPES or data.get("value") is None:
        return jsonify({"error": f"sensor_type (one of {SENSOR_TYPES}) and value are required"}), 400

    reading = SensorReading(
        warehouse_id=data.get("warehouse_id"), shipment_id=data.get("shipment_id"),
        sensor_type=data["sensor_type"], value=data["value"], unit=data.get("unit"),
    )
    db.session.add(reading)
    db.session.commit()

    alert = evaluate_reading(reading)
    response = reading.to_dict()
    response["alert_triggered"] = alert.to_dict() if alert else None
    return jsonify(response), 201
