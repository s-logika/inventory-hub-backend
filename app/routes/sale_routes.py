from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import sale_controller as ctrl

sale_bp = Blueprint("sales", __name__, url_prefix="/api/sales")


@sale_bp.route("/", methods=["POST"])
@jwt_required()
def create_sale():
    return ctrl.create_sale()


@sale_bp.route("/", methods=["GET"])
@jwt_required()
def list_sales():
    return ctrl.list_sales()


@sale_bp.route("/<int:sale_id>", methods=["GET"])
@jwt_required()
def get_sale(sale_id):
    return ctrl.get_sale(sale_id)
