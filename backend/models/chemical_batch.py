import uuid
from datetime import datetime, timezone
from backend.extensions import db

BATCH_STATUSES = ["created", "in_production", "in_warehouse", "in_transit",
                   "at_customs", "exported", "delivered", "recalled"]


class ChemicalBatch(db.Model):
    __tablename__ = "chemical_batches"

    id = db.Column(db.Integer, primary_key=True)
    batch_code = db.Column(db.String(64), unique=True, nullable=False,
                            default=lambda: f"BATCH-{uuid.uuid4().hex[:10].upper()}")

    chemical_id = db.Column(db.Integer, db.ForeignKey("chemicals.id"), nullable=False)
    chemical = db.relationship("Chemical", back_populates="batches")

    factory_id = db.Column(db.Integer, db.ForeignKey("factories.id"), nullable=False)
    factory = db.relationship("Factory", back_populates="batches")

    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), default="kg")
    status = db.Column(db.String(30), default="created", index=True)

    qr_code_path = db.Column(db.String(255))   # relative static path to generated QR image
    rfid_tag = db.Column(db.String(100), unique=True)

    produced_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    expiry_at = db.Column(db.DateTime)

    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_by = db.relationship("User")

    inventory_entries = db.relationship("Inventory", back_populates="batch", lazy="dynamic")
    shipments = db.relationship("Shipment", back_populates="batch", lazy="dynamic")
    export_records = db.relationship("ExportRecord", back_populates="batch", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "batch_code": self.batch_code,
            "chemical": self.chemical.name if self.chemical else None,
            "chemical_id": self.chemical_id,
            "factory": self.factory.name if self.factory else None,
            "factory_id": self.factory_id,
            "quantity": self.quantity, "unit": self.unit, "status": self.status,
            "qr_code_path": self.qr_code_path, "rfid_tag": self.rfid_tag,
            "produced_at": self.produced_at.isoformat() if self.produced_at else None,
            "expiry_at": self.expiry_at.isoformat() if self.expiry_at else None,
        }
