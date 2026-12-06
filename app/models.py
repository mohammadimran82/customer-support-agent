
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(20))

    orders = relationship("Order", back_populates="customer")
    tickets = relationship("SupportTicket", back_populates="customer")


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    product_name = Column(String(150), nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String(50), nullable=False)
    tracking_number = Column(String(100))

    customer = relationship("Customer", back_populates="orders")
    tickets = relationship("SupportTicket", back_populates="order")


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    ticket_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=True)
    issue = Column(Text, nullable=False)
    status = Column(String(50), default="Open")

    customer = relationship("Customer", back_populates="tickets")
    order = relationship("Order", back_populates="tickets")
