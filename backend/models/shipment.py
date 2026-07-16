import uuid
from datetime import datetime, timezone
from backend.extensions import db

SHIPMENT_STATUSES = ["scheduled", "picked_up", "in_transit", "delivered", "delayed", "cancelled"]


class Shipment(db.Model):
    __tablename__ = "shipments"

    id = db.Column(db.Integer, primary_key=True)
    tracking_code = db.Column(db.String(64), unique=True, nullable=False,
                               default=lambda: f"SHIP-{uuid.uuid4().hex[:10].upper()}")

    batch_id = db.Column(db.Integer, db.ForeignKey("chemical_batches.id"), nullable=False)
    batch = db.relationship("ChemicalBatch", back_populates="shipments")

    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"))
    vehicle = db.relationship("Vehicle", back_populates="shipments")

    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    driver = db.relationship("Driver")

    origin = db.Column(db.String(255))
    destination = db.Column(db.String(255))
    status = db.Column(db.String(30), default="scheduled", index=True)

    dispatched_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    gps_logs = db.relationship("GPSLog", back_populates="shipment", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "tracking_code": self.tracking_code,
            "batch_id": self.batch_id,
            "batch_code": self.batch.batch_code if self.batch else None,
            "vehicle": self.vehicle.registration_number if self.vehicle else None,
            "driver": self.driver.full_name if self.driver else None,
            "origin": self.origin, "destination": self.destination,
            "status": self.status,
            "dispatched_at": self.dispatched_at.isoformat() if self.dispatched_at else None,
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None,
        }
