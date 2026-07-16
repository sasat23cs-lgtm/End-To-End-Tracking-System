from backend.extensions import db


class Driver(db.Model):
    __tablename__ = "drivers"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    license_number = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20))

    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"))
    vehicle = db.relationship("Vehicle", back_populates="drivers")

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id, "full_name": self.full_name,
            "license_number": self.license_number, "phone": self.phone,
            "vehicle_id": self.vehicle_id,
        }
