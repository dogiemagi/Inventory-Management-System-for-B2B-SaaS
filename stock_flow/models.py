from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


# =========================
# Company
# =========================
class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    warehouses = db.relationship("Warehouse", backref="company", cascade="all, delete-orphan")
    products = db.relationship("Product", backref="company", cascade="all, delete-orphan")


# =========================
# Warehouse
# =========================
class Warehouse(db.Model):
    __tablename__ = "warehouses"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    inventories = db.relationship("Inventory", backref="warehouse", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("company_id", "name", name="uq_company_warehouse"),
    )


# =========================
# Supplier
# =========================
class Supplier(db.Model):
    __tablename__ = "suppliers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    contact_email = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# =========================
# Product
# =========================
class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    sku = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    product_type = db.Column(db.String(50), default="standard")  # standard | bundle
    default_low_stock_threshold = db.Column(db.Integer, default=10)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    inventories = db.relationship("Inventory", backref="product", cascade="all, delete-orphan")
    suppliers = db.relationship("ProductSupplier", backref="product", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("company_id", "sku", name="uq_company_sku"),
        db.Index("idx_company_sku", "company_id", "sku"),
    )


# =========================
# Product ↔ Supplier (M:N)
# =========================
class ProductSupplier(db.Model):
    __tablename__ = "product_suppliers"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey("suppliers.id"), nullable=False)
    lead_time_days = db.Column(db.Integer, default=7)
    minimum_order_quantity = db.Column(db.Integer, default=1)

    supplier = db.relationship("Supplier")

    __table_args__ = (
        db.UniqueConstraint("product_id", "supplier_id", name="uq_product_supplier"),
    )


# =========================
# Inventory
# =========================
class Inventory(db.Model):
    __tablename__ = "inventory"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    reserved_quantity = db.Column(db.Integer, nullable=False, default=0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("product_id", "warehouse_id", name="uq_product_warehouse"),
        db.CheckConstraint("quantity >= 0", name="chk_quantity_non_negative"),
        db.CheckConstraint("reserved_quantity >= 0", name="chk_reserved_non_negative"),
    )


# =========================
# Inventory Transactions (Audit Log)
# =========================
class InventoryTransaction(db.Model):
    __tablename__ = "inventory_transactions"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False)
    transaction_type = db.Column(db.String(50), nullable=False)
    quantity_change = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.Index(
            "idx_inventory_tx_recent",
            "product_id",
            "warehouse_id",
            "created_at"
        ),
    )


# =========================
# Bundle Components
# =========================
class BundleComponent(db.Model):
    __tablename__ = "bundle_components"

    id = db.Column(db.Integer, primary_key=True)
    bundle_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    component_product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("bundle_id", "component_product_id", name="uq_bundle_component"),
        db.CheckConstraint("quantity > 0", name="chk_bundle_quantity_positive"),
    )
