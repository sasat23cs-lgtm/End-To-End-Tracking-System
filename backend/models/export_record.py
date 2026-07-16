import uuid
from datetime import datetime, timezone
from backend.extensions import db

EXPORT_STATUSES = ["requested", "approved", "rejected", "shipped", "delivered"]


class ExportRecord(db.Model):
    __tablename__ = "export_records"

    id = db.Column(db.Integer, primary_key=True)
    export_code = db.Column(db.String(64), unique=True, nullable=False,
                             default=lambda: f"EXP-{uuid.uuid4().hex[:10].upper()}")

    batch_id = db.Column(db.Integer, db.ForeignKey("chemical_batches.id"), nullable=False)
    batch = db.relationship("ChemicalBatch", back_populates="export_records")

    destination_country = db.Column(db.String(100), nullable=False)
    consignee_name = db.Column(db.String(150))
    manifest_reference = db.Column(db.String(150))

    requested_by_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    requested_by = db.relationship("User", foreign_keys=[requested_by_id])

    approved_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    approved_by = db.relationship("User", foreign_keys=[approved_by_id])

    status = db.Column(db.String(30), default="requested", index=True)

    requested_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    approved_at = db.Column(db.DateTime)
    delivery_confirmed_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id, "export_code": self.export_code,
            "batch_id": self.batch_id,
            "batch_code": self.batch.batch_code if self.batch else None,
            "destination_country": self.destination_country,
            "consignee_name": self.consignee_name,
            "manifest_reference": self.manifest_reference,
            "status": self.status,
            "requested_at": self.requested_at.isoformat() if self.requested_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "delivery_confirmed_at": self.delivery_confirmed_at.isoformat() if self.delivery_confirmed_at else None,
        }
