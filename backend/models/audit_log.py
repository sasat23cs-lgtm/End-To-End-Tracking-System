from datetime import datetime, timezone
from backend.extensions import db


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    user = db.relationship("User")

    action = db.Column(db.String(100), nullable=False)       # e.g. "CREATE_BATCH"
    entity_type = db.Column(db.String(50))                    # e.g. "ChemicalBatch"
    entity_id = db.Column(db.Integer)
    details = db.Column(db.Text)                              # free-text / JSON string
    ip_address = db.Column(db.String(64))

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user": self.user.username if self.user else "system",
            "action": self.action, "entity_type": self.entity_type,
            "entity_id": self.entity_id, "details": self.details,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
