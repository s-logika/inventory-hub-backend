from flask import jsonify
from sqlalchemy import func

from app.extensions import db
from app.models.product_model import Product
from app.models.sale_model import Sale
from app.models.sale_item_model import SaleItem


def get_dashboard():
    try:
        total_revenue = db.session.query(func.sum(Sale.total_amount)).scalar() or 0.0
        units_sold = db.session.query(func.sum(SaleItem.quantity)).scalar() or 0
        total_sales = Sale.query.count()

        products = Product.query.all()
        low_stock_items = [p.to_dict() for p in products if p.is_low_stock]

        return jsonify({
            "total_revenue": round(float(total_revenue), 2),
            "units_sold": int(units_sold),
            "total_sales": total_sales,
            "low_stock_count": len(low_stock_items),
            "low_stock_items": low_stock_items,
        }), 200
    except Exception:
        return jsonify({"error": "An internal server error occurred."}), 500
