from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import product_contoller as ctrl

product_bp = Blueprint("products", __name__, url_prefix="/api/products")


@product_bp.route("/", methods=["GET"])
def get_all_products():
    return ctrl.get_all_products()


@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    return ctrl.get_product(product_id)


@product_bp.route("/", methods=["POST"])
@jwt_required()
def create_product():
    return ctrl.create_product()


@product_bp.route("/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id):
    return ctrl.update_product(product_id)


@product_bp.route("/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id):
    return ctrl.delete_product(product_id)


@product_bp.route("/<int:product_id>/restock", methods=["POST"])
@jwt_required()
def restock_product(product_id):
    return ctrl.restock_product(product_id)
