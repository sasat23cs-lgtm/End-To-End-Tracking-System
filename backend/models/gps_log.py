from datetime import datetime, timezone
from backend.extensions import db


class GPSLog(db.Model):
    __tablename__ = "gps_logs"

    id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.id"), nullable=False)
    shipment = db.relationship("Shipment", back_populates="gps_logs")

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    speed_kmph = db.Column(db.Float)
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            "id": self.id, "shipment_id": self.shipment_id,
            "latitude": self.latitude, "longitude": self.longitude,
            "speed_kmph": self.speed_kmph,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }
