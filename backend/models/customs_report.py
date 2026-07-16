from datetime import datetime, timezone
from backend.extensions import db

CUSTOMS_STATUSES = ["pending", "under_review", "cleared", "rejected"]


class CustomsReport(db.Model):
    __tablename__ = "customs_reports"

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("chemical_batches.id"), nullable=False)
    batch = db.relationship("ChemicalBatch")

    inspector_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    inspector = db.relationship("User")

    inspection_notes = db.Column(db.Text)
    status = db.Column(db.String(30), default="pending", index=True)
    clearance_number = db.Column(db.String(100))

    inspected_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    cleared_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id, "batch_id": self.batch_id,
            "batch_code": self.batch.batch_code if self.batch else None,
            "inspector": self.inspector.full_name if self.inspector else None,
            "inspection_notes": self.inspection_notes, "status": self.status,
            "clearance_number": self.clearance_number,
            "inspected_at": self.inspected_at.isoformat() if self.inspected_at else None,
            "cleared_at": self.cleared_at.isoformat() if self.cleared_at else None,
        }
