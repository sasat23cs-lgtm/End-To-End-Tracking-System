from datetime import datetime, timezone
from backend.extensions import db


class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(50), unique=True, nullable=False)
    vehicle_type = db.Column(db.String(50))  # truck, van, container...
    capacity = db.Column(db.Float)
    status = db.Column(db.String(30), default="available")  # available | in_transit | maintenance

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    drivers = db.relationship("Driver", back_populates="vehicle", lazy="dynamic")
    shipments = db.relationship("Shipment", back_populates="vehicle", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "registration_number": self.registration_number,
            "vehicle_type": self.vehicle_type, "capacity": self.capacity,
            "status": self.status,
        }
