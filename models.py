from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String(10), nullable=False)  # seller | client

    items = relationship("Item", back_populates="seller")
    orders = relationship("Order", back_populates="client")

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String)
    price_cents = Column(Integer, nullable=False)
    stock = Column(Integer, nullable=False)

    seller_id = Column(Integer, ForeignKey("users.id"))
    seller = relationship("User", back_populates="items")

    orders = relationship("Order", back_populates="item")

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    quantity = Column(Integer, nullable=False)

    customer_name = Column(String(100), nullable=False)
    address = Column(String(200), nullable=False)
    phone = Column(String(50), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    item_id = Column(Integer, ForeignKey("items.id"))
    client_id = Column(Integer, ForeignKey("users.id"))

    item = relationship("Item", back_populates="orders")
    client = relationship("User", back_populates="orders")
