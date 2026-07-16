from datetime import datetime, timezone
from backend.extensions import db


class Inventory(db.Model):
    __tablename__ = "inventory"

    id = db.Column(db.Integer, primary_key=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False)
    warehouse = db.relationship("Warehouse", back_populates="inventory_entries")

    batch_id = db.Column(db.Integer, db.ForeignKey("chemical_batches.id"), nullable=False)
    batch = db.relationship("ChemicalBatch", back_populates="inventory_entries")

    quantity = db.Column(db.Float, nullable=False)
    movement_type = db.Column(db.String(20), default="inbound")  # inbound | outbound | adjustment
    remarks = db.Column(db.String(255))

    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id, "warehouse_id": self.warehouse_id,
            "warehouse": self.warehouse.name if self.warehouse else None,
            "batch_id": self.batch_id,
            "batch_code": self.batch.batch_code if self.batch else None,
            "quantity": self.quantity, "movement_type": self.movement_type,
            "remarks": self.remarks,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }
