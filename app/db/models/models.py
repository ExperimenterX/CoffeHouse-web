"""ORM mappings. The database itself is defined by schema.sql and database/migrations."""
from sqlalchemy import (
    TIMESTAMP, Boolean, Column, Date, ForeignKey, Integer, Numeric, String, Text, Time, func,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Employee(Base):
    __tablename__ = "employee"
    ssn = Column(String(11), primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    salary = Column(Numeric(8, 2))
    manager_ssn = Column(String(11), ForeignKey("employee.ssn", ondelete="SET NULL"))
    is_active = Column(Boolean, nullable=False, default=True)


class Manager(Base):
    __tablename__ = "manager"
    ssn = Column(String(11), ForeignKey("employee.ssn", ondelete="CASCADE"), primary_key=True)
    ownership = Column(Numeric(5, 2))


class Barista(Base):
    __tablename__ = "barista"
    ssn = Column(String(11), ForeignKey("employee.ssn", ondelete="CASCADE"), primary_key=True)


class Account(Base):
    __tablename__ = "account"
    account_id = Column(Integer, primary_key=True)
    employee_ssn = Column(String(11), ForeignKey("employee.ssn", ondelete="CASCADE"), nullable=False, unique=True)
    password_hash = Column(Text, nullable=False)
    must_change_password = Column(Boolean, nullable=False, default=True)
    token_version = Column(Integer, nullable=False, default=1)
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class ShiftSchedule(Base):
    __tablename__ = "shift_schedule"
    schedule_id = Column(Integer, primary_key=True)
    barista_ssn = Column(String(11), ForeignKey("barista.ssn", ondelete="CASCADE"), nullable=False)
    day_of_week = Column(String(10), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    effective_from = Column(Date, nullable=False, server_default=func.current_date())
    effective_to = Column(Date)


class Customer(Base):
    __tablename__ = "customer"
    customer_id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())


class MenuItem(Base):
    __tablename__ = "menuitem"
    name = Column(String(100), primary_key=True)
    type = Column(String(50))
    size = Column(String(10))
    price = Column(Numeric)
    hot_or_cold = Column(String(10))
    is_gluten_free = Column(Boolean)
    is_vegan = Column(Boolean)
    contains_dairy = Column(Boolean)


class Promotion(Base):
    __tablename__ = "promotion"
    promo_id = Column(Integer, primary_key=True)
    discount = Column(Numeric(4, 2))
    day = Column(String(10))
    start_time = Column(Time)
    end_time = Column(Time)
    description = Column(Text)
    is_active = Column(Boolean, nullable=False, default=True)
    items = relationship("PromotedMenuItem", cascade="all, delete-orphan", lazy="selectin")


class PromotedMenuItem(Base):
    __tablename__ = "promoted_menu_items"
    promo_id = Column(Integer, ForeignKey("promotion.promo_id"), primary_key=True)
    name = Column(Text, ForeignKey("menuitem.name"), primary_key=True)


class Order(Base):
    __tablename__ = "orders"
    order_id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp())
    total_amt = Column(Numeric)
    payment_method = Column(String(15))
    prepared_by = Column(String(11), ForeignKey("barista.ssn"))
    customer_id = Column(Integer, ForeignKey("customer.customer_id"))
    status = Column(String(20), nullable=False, default="pending_payment")
    access_token = Column(String(64), unique=True)
    paid_at = Column(TIMESTAMP)
    completed_at = Column(TIMESTAMP)
    stock_returned = Column(Boolean, nullable=False, default=False)
    lines = relationship("OrderLine", lazy="selectin", order_by="OrderLine.menu_item")
    customer = relationship("Customer", lazy="selectin")  # no join: rows are locked FOR UPDATE


class OrderLine(Base):
    __tablename__ = "customer_orders"
    order_id = Column(Integer, ForeignKey("orders.order_id"), primary_key=True)
    menu_item = Column(String(50), ForeignKey("menuitem.name"), primary_key=True)
    item_quant = Column(Integer, nullable=False)
    unit_price = Column(Numeric(8, 2))
    unit_cost = Column(Numeric(10, 4))
    discount_amt = Column(Numeric(8, 2), nullable=False, default=0)
    promo_id = Column(Integer, ForeignKey("promotion.promo_id"))


class Recipe(Base):
    __tablename__ = "recipe"
    recipe_id = Column(Integer, primary_key=True)
    recipe_name = Column(Text, ForeignKey("menuitem.name"))
    description = Column(Text)


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    inventory_name = Column(Text, ForeignKey("inventory.name"), primary_key=True)
    recipe_id = Column(Integer, ForeignKey("recipe.recipe_id"), primary_key=True)
    quantity = Column(Numeric)


class Inventory(Base):
    __tablename__ = "inventory"
    name = Column(Text, primary_key=True)
    unit = Column(String(20))
    price = Column(Numeric(6, 2), nullable=False)
    stock_quantity = Column(Numeric(12, 2), nullable=False)


class Refill(Base):
    __tablename__ = "refill"
    refill_id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp())
    total_amt = Column(Numeric(12, 2))
    placed_by = Column(String(11), ForeignKey("manager.ssn"))


class Restock(Base):
    __tablename__ = "restocks"
    inventory_name = Column(String(100), ForeignKey("inventory.name"), primary_key=True)
    refill_id = Column(Integer, ForeignKey("refill.refill_id"), primary_key=True)
    refill_quant = Column(Numeric(12, 2))


class RestockRequest(Base):
    __tablename__ = "restock_request"
    request_id = Column(Integer, primary_key=True)
    inventory_name = Column(Text, ForeignKey("inventory.name"), nullable=False)
    quantity = Column(Numeric(12, 2), nullable=False)
    note = Column(String(255))
    status = Column(String(20), nullable=False, default="pending")
    requested_by = Column(String(11), ForeignKey("employee.ssn"), nullable=False)
    requested_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    reviewed_by = Column(String(11), ForeignKey("manager.ssn"))
    reviewed_at = Column(TIMESTAMP)
    refill_id = Column(Integer, ForeignKey("refill.refill_id"))


class Transaction(Base):
    __tablename__ = "transactions"
    trans_id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP, server_default=func.current_timestamp())
    type = Column(String(20), nullable=False)
    amount = Column(Numeric(12, 2))
    balance = Column(Numeric(12, 2))


class OrderUpdate(Base):
    __tablename__ = "order_update"
    trans_id = Column(Integer, ForeignKey("transactions.trans_id"), primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))


class RefillUpdate(Base):
    __tablename__ = "refil_update"
    trans_id = Column(Integer, ForeignKey("transactions.trans_id"), primary_key=True)
    refill_id = Column(Integer, ForeignKey("refill.refill_id"))
