from datetime import datetime, timezone
from backend.extensions import db


class Factory(db.Model):
    __tablename__ = "factories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    license_number = db.Column(db.String(100), unique=True, nullable=False)
    address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    country = db.Column(db.String(100), default="India")
    contact_person = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))

    manager_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    manager = db.relationship("User")

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    batches = db.relationship("ChemicalBatch", back_populates="factory", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "license_number": self.license_number,
            "address": self.address, "city": self.city, "state": self.state,
            "country": self.country, "contact_person": self.contact_person,
            "contact_phone": self.contact_phone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
