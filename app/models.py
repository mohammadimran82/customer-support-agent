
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

    # Existing order fields
    order_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    product_name = Column(String(150), nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String(50), nullable=False)
    tracking_number = Column(String(100))

    # Booking location
    booking_city = Column(String(100), nullable=True)
    booking_latitude = Column(Float, nullable=True)
    booking_longitude = Column(Float, nullable=True)

    # Warehouse information
    warehouse_name = Column(String(150), nullable=True)
    warehouse_city = Column(String(100), nullable=True)
    warehouse_latitude = Column(Float, nullable=True)
    warehouse_longitude = Column(Float, nullable=True)

    # Delivery destination
    destination_address = Column(Text, nullable=True)
    destination_city = Column(String(100), nullable=True)
    destination_latitude = Column(Float, nullable=True)
    destination_longitude = Column(Float, nullable=True)

    # Delivery information
    delivery_partner = Column(String(100), nullable=True)
    estimated_delivery_date = Column(String(30), nullable=True)

    # Pricing and coupons
    delivery_charge = Column(Float, nullable=True, default=0.0)
    coupon_code = Column(String(50), nullable=True)
    discount_percentage = Column(Float, nullable=True, default=0.0)
    discount_amount = Column(Float, nullable=True, default=0.0)
    final_amount = Column(Float, nullable=True)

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
