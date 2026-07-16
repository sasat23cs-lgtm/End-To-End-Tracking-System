from datetime import datetime, timezone
from backend.extensions import db


class Warehouse(db.Model):
    __tablename__ = "warehouses"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(255))
    city = db.Column(db.String(100))
    capacity = db.Column(db.Float)  # in configured unit (e.g. kg)
    manager_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    manager = db.relationship("User")

    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    inventory_entries = db.relationship("Inventory", back_populates="warehouse", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "location": self.location,
            "city": self.city, "capacity": self.capacity,
            "latitude": self.latitude, "longitude": self.longitude,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
