from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models.chemical import Chemical
from backend.utils.decorators import roles_required, any_authenticated
from backend.utils.audit import log_action

chemicals_bp = Blueprint("chemicals", __name__)


@chemicals_bp.get("")
@any_authenticated
def list_chemicals():
    q = request.args.get("q", "").strip()
    query = Chemical.query
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(Chemical.name.ilike(like), Chemical.cas_number.ilike(like)))
    chemicals = query.order_by(Chemical.name).all()
    return jsonify([c.to_dict() for c in chemicals]), 200


@chemicals_bp.get("/<int:chemical_id>")
@any_authenticated
def get_chemical(chemical_id):
    chemical = Chemical.query.get_or_404(chemical_id)
    return jsonify(chemical.to_dict()), 200


@chemicals_bp.post("")
@roles_required("admin", "manufacturer")
def create_chemical():
    data = request.get_json(force=True) or {}
    if not data.get("name"):
        return jsonify({"error": "name is required"}), 400

    chemical = Chemical(
        name=data["name"], cas_number=data.get("cas_number"),
        category=data.get("category"), unit_of_measure=data.get("unit_of_measure", "kg"),
        handling_class=data.get("handling_class"), description=data.get("description"),
    )
    db.session.add(chemical)
    db.session.commit()
    log_action("CREATE_CHEMICAL", "Chemical", chemical.id, chemical.name)
    return jsonify(chemical.to_dict()), 201


@chemicals_bp.put("/<int:chemical_id>")
@roles_required("admin", "manufacturer")
def update_chemical(chemical_id):
    chemical = Chemical.query.get_or_404(chemical_id)
    data = request.get_json(force=True) or {}
    for field in ["name", "cas_number", "category", "unit_of_measure", "handling_class",
                  "description", "is_active"]:
        if field in data:
            setattr(chemical, field, data[field])
    db.session.commit()
    log_action("UPDATE_CHEMICAL", "Chemical", chemical.id)
    return jsonify(chemical.to_dict()), 200


@chemicals_bp.delete("/<int:chemical_id>")
@roles_required("admin")
def delete_chemical(chemical_id):
    chemical = Chemical.query.get_or_404(chemical_id)
    db.session.delete(chemical)
    db.session.commit()
    log_action("DELETE_CHEMICAL", "Chemical", chemical_id)
    return jsonify({"message": "Chemical deleted"}), 200
