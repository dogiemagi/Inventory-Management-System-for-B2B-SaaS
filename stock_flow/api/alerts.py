from flask import Blueprint, jsonify
from sqlalchemy import func, and_
from datetime import datetime, timedelta

from models import (
    db,
    Product,
    Inventory,
    Warehouse,
    Supplier,
    ProductSupplier,
    InventoryTransaction
)

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.route("/api/companies/<int:company_id>/alerts/low-stock", methods=["GET"])
def get_low_stock_alerts(company_id):
    """
    Returns low-stock alerts for a company across all its warehouses.

    Business rules:
    - Low-stock threshold varies by product
    - Only products with recent sales activity (last 30 days)
    - Supports multiple warehouses
    - Includes supplier information for reordering
    """

    THRESHOLD_DAYS = 30
    since_date = datetime.utcnow() - timedelta(days=THRESHOLD_DAYS)

    # 1. Fetch all warehouses for the company
    warehouses = db.session.query(
        Warehouse.id,
        Warehouse.name
    ).filter(
        Warehouse.company_id == company_id
    ).all()

    alerts = []

    # 2. Process each warehouse independently
    for warehouse_id, warehouse_name in warehouses:

        # Subquery: products with recent activity
        recent_activity_subq = db.session.query(
            InventoryTransaction.product_id.label("product_id"),
            func.sum(
                func.abs(InventoryTransaction.quantity_change)
            ).label("total_volume")
        ).filter(
            and_(
                InventoryTransaction.warehouse_id == warehouse_id,
                InventoryTransaction.created_at >= since_date
            )
        ).group_by(
            InventoryTransaction.product_id
        ).subquery()

        # 3. Low-stock products with recent activity
        low_stock_products = db.session.query(
            Inventory.product_id,
            Product.name,
            Product.sku,
            Product.default_low_stock_threshold.label("threshold"),
            (Inventory.quantity - Inventory.reserved_quantity).label("current_stock")
        ).join(
            Product, Product.id == Inventory.product_id
        ).join(
            recent_activity_subq,
            recent_activity_subq.c.product_id == Inventory.product_id
        ).filter(
            and_(
                Inventory.warehouse_id == warehouse_id,
                (Inventory.quantity - Inventory.reserved_quantity)
                < Product.default_low_stock_threshold,
                recent_activity_subq.c.total_volume > 0
            )
        ).all()

        # 4. Build alert response
        for product_id, product_name, sku, threshold, current_stock in low_stock_products:

            # Average daily sales (safe default = 1)
            avg_daily_sales = db.session.query(
                func.avg(func.abs(InventoryTransaction.quantity_change))
            ).filter(
                and_(
                    InventoryTransaction.product_id == product_id,
                    InventoryTransaction.warehouse_id == warehouse_id,
                    InventoryTransaction.created_at >= since_date
                )
            ).scalar() or 1

            days_until_stockout = max(
                0, int(current_stock / avg_daily_sales)
            )

            # Primary supplier (first linked supplier)
            supplier = db.session.query(Supplier).join(
                ProductSupplier,
                Supplier.id == ProductSupplier.supplier_id
            ).filter(
                ProductSupplier.product_id == product_id
            ).first()

            alerts.append({
                "product_id": product_id,
                "product_name": product_name,
                "sku": sku,
                "warehouse_id": warehouse_id,
                "warehouse_name": warehouse_name,
                "current_stock": current_stock,
                "threshold": threshold,
                "days_until_stockout": days_until_stockout,
                "supplier": {
                    "id": supplier.id if supplier else None,
                    "name": supplier.name if supplier else "No supplier",
                    "contact_email": supplier.contact_email if supplier else None
                }
            })

    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    }), 200
