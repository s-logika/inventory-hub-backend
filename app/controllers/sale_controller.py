from datetime import datetime
from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models.product_model import Product
from app.models.sale_model import Sale
from app.models.sale_item_model import SaleItem


def create_sale():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body is required."}), 400

    items = data.get("items", [])
    if not items:
        return jsonify({"error": "Sale must have at least one item."}), 400

    staff_id = get_jwt_identity()

    try:
        total = 0.0
        validated = []

        for item in items:
            pid = item.get("product_id")
            qty = item.get("quantity")

            if not pid or qty is None:
                return jsonify({"error": "Each item requires product_id and quantity."}), 400

            product = db.session.get(Product, int(pid))
            if not product:
                return jsonify({"error": f"Product with id {pid} not found."}), 404

            qty = int(qty)
            if qty <= 0:
                return jsonify({"error": f"Quantity for '{product.name}' must be greater than 0."}), 400

            if product.quantity < qty:
                return jsonify({"error": f"Insufficient stock for '{product.name}'. Available: {product.quantity}."}), 400

            validated.append((product, qty))
            total += product.price * qty

        sale = Sale(staff_id=int(staff_id), total_amount=round(total, 2))
        db.session.add(sale)
        db.session.flush()

        for product, qty in validated:
            db.session.add(SaleItem(
                sale_id=sale.id,
                product_id=product.id,
                quantity=qty,
                unit_price=product.price,
            ))
            product.quantity -= qty

        db.session.commit()
        return jsonify({"message": "Sale recorded successfully.", "sale": sale.to_dict()}), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500


def list_sales():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        query = Sale.query

        if start_date:
            query = query.filter(Sale.created_at >= datetime.strptime(start_date, "%Y-%m-%d"))
        if end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            query = query.filter(Sale.created_at <= end)

        sales = query.order_by(Sale.created_at.desc()).all()
        return jsonify({"sales": [s.to_dict() for s in sales]}), 200
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400
    except Exception:
        return jsonify({"error": "An internal server error occurred."}), 500


def get_sale(sale_id):
    try:
        sale = db.session.get(Sale, sale_id)
        if not sale:
            return jsonify({"error": "Sale not found."}), 404
        return jsonify({"sale": sale.to_dict()}), 200
    except Exception:
        return jsonify({"error": "An internal server error occurred."}), 500
