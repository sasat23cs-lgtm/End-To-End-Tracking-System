from datetime import datetime, timezone
from backend.extensions import db


class Chemical(db.Model):
    """
    Master record for a chemical the organisation tracks.
    NOTE: this table stores regulatory/administrative metadata only
    (name, CAS number, schedule/category, handling class, unit of
    measure) — no synthesis, formulation, or production-process detail
    is stored here or anywhere in this system.
    """
    __tablename__ = "chemicals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    cas_number = db.Column(db.String(50), index=True)
    category = db.Column(db.String(100))  # e.g. regulatory schedule/category label
    unit_of_measure = db.Column(db.String(20), default="kg")
    handling_class = db.Column(db.String(50))  # e.g. "Class A", "Restricted" — label only
    description = db.Column(db.Text)

    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    batches = db.relationship("ChemicalBatch", back_populates="chemical", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "cas_number": self.cas_number,
            "category": self.category, "unit_of_measure": self.unit_of_measure,
            "handling_class": self.handling_class, "description": self.description,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
