"""
Import every model here so that `db.create_all()` (see seed.py) and
Alembic/Flask-Migrate autogeneration can discover the full schema from
a single import of `backend.models`.
"""
from .role import Role
from .user import User
from .factory import Factory
from .chemical import Chemical
from .chemical_batch import ChemicalBatch
from .warehouse import Warehouse
from .inventory import Inventory
from .vehicle import Vehicle
from .driver import Driver
from .shipment import Shipment
from .gps_log import GPSLog
from .sensor_reading import SensorReading
from .alert import Alert
from .customs_report import CustomsReport
from .export_record import ExportRecord
from .audit_log import AuditLog

__all__ = [
    "Role", "User", "Factory", "Chemical", "ChemicalBatch", "Warehouse",
    "Inventory", "Vehicle", "Driver", "Shipment", "GPSLog", "SensorReading",
    "Alert", "CustomsReport", "ExportRecord", "AuditLog",
]
