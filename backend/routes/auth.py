from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required,
    get_jwt_identity, get_jwt, set_access_cookies, set_refresh_cookies,
    unset_jwt_cookies,
)
from backend.extensions import db
from backend.models.user import User
from backend.models.role import Role, ALL_ROLES
from backend.utils.audit import log_action
from backend.utils.decorators import roles_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
@roles_required("admin")  # only an admin may create new accounts
def register():
    data = request.get_json(force=True) or {}
    required = ["full_name", "email", "username", "password", "role"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    if data["role"] not in ALL_ROLES:
        return jsonify({"error": f"Invalid role. Must be one of {ALL_ROLES}"}), 400

    if User.query.filter((User.email == data["email"]) | (User.username == data["username"])).first():
        return jsonify({"error": "A user with that email or username already exists"}), 409

    role = Role.query.filter_by(name=data["role"]).first()
    if not role:
        role = Role(name=data["role"])
        db.session.add(role)
        db.session.flush()

    user = User(
        full_name=data["full_name"], email=data["email"],
        username=data["username"], phone=data.get("phone"), role_id=role.id,
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    log_action("CREATE_USER", "User", user.id, f"Created user {user.username} with role {role.name}")
    return jsonify({"message": "User created", "user": user.to_dict()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(force=True) or {}
    identifier = data.get("username") or data.get("email")
    password = data.get("password")

    if not identifier or not password:
        return jsonify({"error": "username/email and password are required"}), 400

    user = User.query.filter(
        (User.username == identifier) | (User.email == identifier)
    ).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is deactivated. Contact an administrator."}), 403

    additional_claims = {"role": user.role.name, "username": user.username}
    access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=additional_claims)

    user.last_login_at = datetime.now(timezone.utc)
    db.session.commit()
    log_action("LOGIN", "User", user.id)

    resp = jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict(),
    })
    set_access_cookies(resp, access_token)
    set_refresh_cookies(resp, refresh_token)
    return resp, 200


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    claims = get_jwt()
    additional_claims = {"role": claims.get("role"), "username": claims.get("username")}
    new_access_token = create_access_token(identity=identity, additional_claims=additional_claims)
    resp = jsonify({"access_token": new_access_token})
    set_access_cookies(resp, new_access_token)
    return resp, 200


@auth_bp.post("/logout")
@jwt_required()
def logout():
    log_action("LOGOUT")
    resp = jsonify({"message": "Logged out"})
    unset_jwt_cookies(resp)
    return resp, 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user = User.query.get(get_jwt_identity())
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200
