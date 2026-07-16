from datetime import datetime, timezone
from backend.extensions import db

SENSOR_TYPES = ["temperature", "humidity", "gas_leakage", "pressure", "motion"]


class SensorReading(db.Model):
    __tablename__ = "sensor_readings"

    id = db.Column(db.Integer, primary_key=True)

    # A reading can be attached to a warehouse OR a shipment (in-transit sensor)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=True)
    warehouse = db.relationship("Warehouse")
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.id"), nullable=True)
    shipment = db.relationship("Shipment")

    sensor_type = db.Column(db.String(30), nullable=False, index=True)  # see SENSOR_TYPES
    value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20))

    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            "id": self.id, "warehouse_id": self.warehouse_id,
            "shipment_id": self.shipment_id, "sensor_type": self.sensor_type,
            "value": self.value, "unit": self.unit,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }
