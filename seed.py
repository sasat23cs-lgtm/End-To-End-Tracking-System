"""
Creates all tables (if they don't already exist) and inserts:
  - the 6 roles
  - one demo user per role (password: printed to console)
  - a sample factory, chemical, warehouse, vehicle, driver, and batch

Run once from the project root:

    python seed.py
"""
from backend.app import create_app
from backend.extensions import db
from backend.models.role import Role, ALL_ROLES
from backend.models.user import User
from backend.models.factory import Factory
from backend.models.chemical import Chemical
from backend.models.warehouse import Warehouse
from backend.models.vehicle import Vehicle
from backend.models.driver import Driver

DEMO_PASSWORD = "ChangeMe@123"

app = create_app()

with app.app_context():
    db.create_all()

    # --- Roles ---
    role_objs = {}
    for role_name in ALL_ROLES:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
            db.session.flush()
        role_objs[role_name] = role
    db.session.commit()

    # --- Demo users, one per role ---
    demo_users = [
        ("System Admin", "admin@tracker.gov.in", "admin", "admin"),
        ("Ravi Kumar", "manufacturer@tracker.gov.in", "manufacturer1", "manufacturer"),
        ("Anita Sharma", "warehouse@tracker.gov.in", "warehouse1", "warehouse_manager"),
        ("Suresh Yadav", "transport@tracker.gov.in", "transport1", "transport_operator"),
        ("Priya Nair", "customs@tracker.gov.in", "customs1", "customs_officer"),
        ("Vikram Singh", "export@tracker.gov.in", "export1", "export_officer"),
    ]

    created_users = []
    for full_name, email, username, role_name in demo_users:
        user = User.query.filter_by(username=username).first()
        if not user:
            user = User(full_name=full_name, email=email, username=username,
                        role_id=role_objs[role_name].id)
            user.set_password(DEMO_PASSWORD)
            db.session.add(user)
            created_users.append(username)
    db.session.commit()

    # --- Sample reference data (only if empty, so re-running seed.py is safe) ---
    if Factory.query.count() == 0:
        factory = Factory(name="Bharat Chemicals Ltd.", license_number="LIC-2024-0001",
                           address="MIDC Industrial Area", city="Pune", state="Maharashtra")
        db.session.add(factory)

    if Chemical.query.count() == 0:
        chemical = Chemical(name="Sodium Cyanide", cas_number="143-33-9",
                             category="Schedule 3", unit_of_measure="kg",
                             handling_class="Restricted",
                             description="Tracked dual-use precursor chemical (regulatory metadata only).")
        db.session.add(chemical)

    if Warehouse.query.count() == 0:
        warehouse = Warehouse(name="Central Bonded Warehouse", location="JNPT Road",
                               city="Navi Mumbai", capacity=50000,
                               latitude=18.9490, longitude=72.9525)
        db.session.add(warehouse)

    if Vehicle.query.count() == 0:
        vehicle = Vehicle(registration_number="MH-04-AB-1234", vehicle_type="Hazmat Truck", capacity=10000)
        db.session.add(vehicle)

    db.session.commit()

    if Driver.query.count() == 0:
        vehicle = Vehicle.query.first()
        driver = Driver(full_name="Manoj Patil", license_number="DL-MH-04-2019-0001112",
                         phone="+91-9876543210", vehicle_id=vehicle.id if vehicle else None)
        db.session.add(driver)
        db.session.commit()

    print("Database seeded successfully.")
    if created_users:
        print(f"Created demo users: {', '.join(created_users)}")
        print(f"Demo password for all seeded users: {DEMO_PASSWORD}")
    else:
        print("Demo users already existed - no new accounts created.")
