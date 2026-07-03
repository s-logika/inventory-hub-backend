from flask import jsonify, request

from app.extensions import db
from app.models.product_model import Product


def _validate_create_payload(data):
    errors = []
    if not data:
        return ["Request body is required."]

    name = data.get("name")
    if not name or str(name).strip() == "":
        errors.append("name is required.")

    price = data.get("price")
    if price is None:
        errors.append("price is required.")
    else:
        try:
            float(price)
        except (ValueError, TypeError):
            errors.append("price must be a number.")

    quantity = data.get("quantity")
    if quantity is None:
        errors.append("quantity is required.")
    else:
        try:
            int(quantity)
        except (ValueError, TypeError):
            errors.append("quantity must be an integer.")

    sku = data.get("sku")
    if not sku or str(sku).strip() == "":
        errors.append("sku is required.")

    return errors


def get_all_products():
    try:
        products = Product.query.all()
        return jsonify({"products": [p.to_dict() for p in products]}), 200
    except Exception:
        return jsonify({"error": "An internal server error occurred."}), 500


def get_product(product_id):
    try:
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found."}), 404
        return jsonify({"product": product.to_dict()}), 200
    except Exception:
        return jsonify({"error": "An internal server error occurred."}), 500


def create_product():
    data = request.get_json(silent=True)
    errors = _validate_create_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        existing = Product.query.filter_by(sku=str(data.get("sku")).strip()).first()
        if existing:
            return jsonify({"error": "A product with this SKU already exists."}), 409

        product = Product(
            name=str(data.get("name")).strip(),
            price=float(data.get("price")),
            quantity=int(data.get("quantity")),
            sku=str(data.get("sku")).strip(),
            category=data.get("category"),
            manufacturer=data.get("manufacturer"),
            low_stock_threshold=int(data.get("low_stock_threshold", 10)),
        )
        db.session.add(product)
        db.session.commit()
        return jsonify({"message": "Product created successfully.", "product": product.to_dict()}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500


def update_product(product_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body is required."}), 400

    try:
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found."}), 404

        if "name" in data and str(data["name"]).strip():
            product.name = str(data["name"]).strip()
        if "price" in data:
            product.price = float(data["price"])
        if "quantity" in data:
            product.quantity = int(data["quantity"])
        if "category" in data:
            product.category = data["category"]
        if "manufacturer" in data:
            product.manufacturer = data["manufacturer"]
        if "low_stock_threshold" in data:
            product.low_stock_threshold = int(data["low_stock_threshold"])

        db.session.commit()
        return jsonify({"message": "Product updated successfully.", "product": product.to_dict()}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500


def delete_product(product_id):
    try:
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found."}), 404
        db.session.delete(product)
        db.session.commit()
        return jsonify({"message": "Product deleted successfully."}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500


def restock_product(product_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body is required."}), 400

    amount = data.get("quantity")
    if amount is None:
        return jsonify({"error": "quantity is required."}), 400

    try:
        amount = int(amount)
        if amount <= 0:
            return jsonify({"error": "quantity must be greater than 0."}), 400

        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found."}), 404

        product.quantity += amount
        db.session.commit()
        return jsonify({"message": "Product restocked successfully.", "product": product.to_dict()}), 200
    except (ValueError, TypeError):
        return jsonify({"error": "quantity must be a valid integer."}), 400
    except Exception:
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500
