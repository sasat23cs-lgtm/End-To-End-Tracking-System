from datetime import datetime, timezone
from backend.extensions import db

ALERT_SEVERITIES = ["info", "warning", "critical"]


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    severity = db.Column(db.String(20), default="info", index=True)  # info | warning | critical
    source = db.Column(db.String(50))  # e.g. "sensor", "system", "manual"

    sensor_reading_id = db.Column(db.Integer, db.ForeignKey("sensor_readings.id"), nullable=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.id"), nullable=True)

    is_resolved = db.Column(db.Boolean, default=False)
    resolved_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    resolved_at = db.Column(db.DateTime)

    email_sent = db.Column(db.Boolean, default=False)
    sms_sent = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "message": self.message,
            "severity": self.severity, "source": self.source,
            "is_resolved": self.is_resolved,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
