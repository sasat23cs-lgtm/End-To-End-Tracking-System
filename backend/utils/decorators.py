"""
Role-based access control decorators.
Wrap any Flask view with @roles_required("admin", "manufacturer") to
restrict it to users holding one of the listed roles. Must be used
*after* @jwt_required() (i.e. closer to the function).
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


def roles_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if role not in allowed_roles:
                return jsonify({
                    "error": "Forbidden",
                    "message": f"This action requires one of the following roles: {', '.join(allowed_roles)}"
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def any_authenticated(fn):
    """Just require a valid JWT, any role."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        return fn(*args, **kwargs)
    return wrapper
