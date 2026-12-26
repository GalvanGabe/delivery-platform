from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy_utils.types import ChoiceType

db = create_engine("sqlite:///database.db")

# alembic revision --autogenerate -m "Initial migration"
# alembic upgrade head 

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    name = Column("name", String)
    email = Column("email", String, nullable=False)
    password = Column("password", String)
    active = Column("active", Boolean)
    admin = Column("admin", Boolean, default=False)
    orders = relationship("Order", cascade="all, delete")

    def __init__(self, name, email, password, active=True, admin=False):
        self.name = name
        self.email = email
        self.password = password
        self.active = active
        self.admin = admin

class Order(Base):
    __tablename__ = "orders"

    ORDER_STATUSES = (
        ("PENDENTE", "PENDENTE"),
        ("CANCELADO", "CANCELADO"),
        ("FINALIZADO", "FINALIZADO")
    )

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    status = Column("status", ChoiceType(choices=ORDER_STATUSES))
    user = Column("user", ForeignKey("users.id"))
    amount = Column("amount", Float)
    itens = relationship("Item", cascade="all, delete")

    def __init__(self, user, status="PENDENTE", amount=0):
        self.user = user
        self.amount = amount
        self.status = status

    def calculate__price(self):
        self.amount = sum(item.price * item.quantity for item in self.itens)

class Item(Base):
    __tablename__ = "items"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantity = Column("quantity", Integer)
    product = Column("product", String)
    price = Column("price", Float)
    order = Column("order", ForeignKey("orders.id"))

    def __init__(self, quantity, product, price, order):
        self.quantity = quantity
        self.product = product
        self.price = price
        self.order = order