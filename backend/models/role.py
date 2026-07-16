from backend.extensions import db

ROLE_ADMIN = "admin"
ROLE_MANUFACTURER = "manufacturer"
ROLE_WAREHOUSE_MANAGER = "warehouse_manager"
ROLE_TRANSPORT_OPERATOR = "transport_operator"
ROLE_CUSTOMS_OFFICER = "customs_officer"
ROLE_EXPORT_OFFICER = "export_officer"

ALL_ROLES = [
    ROLE_ADMIN, ROLE_MANUFACTURER, ROLE_WAREHOUSE_MANAGER,
    ROLE_TRANSPORT_OPERATOR, ROLE_CUSTOMS_OFFICER, ROLE_EXPORT_OFFICER,
]


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(255))

    users = db.relationship("User", back_populates="role", lazy="dynamic")

    def __repr__(self):
        return f"<Role {self.name}>"
