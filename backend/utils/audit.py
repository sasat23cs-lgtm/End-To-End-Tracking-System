"""
Central helper for writing to the AuditLogs table. Call this from every
route that creates, updates, deletes, or approves something so the
system meets the "complete traceability" requirement.
"""
from flask import request
from flask_jwt_extended import get_jwt_identity
from backend.extensions import db
from backend.models.audit_log import AuditLog


def log_action(action: str, entity_type: str = None, entity_id: int = None, details: str = None):
    try:
        user_id = get_jwt_identity()
    except Exception:
        user_id = None

    entry = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
        ip_address=request.remote_addr if request else None,
    )
    db.session.add(entry)
    db.session.commit()
    return entry
