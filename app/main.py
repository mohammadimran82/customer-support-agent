
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, Order, SupportTicket
from app.agent import chat_with_agent
from app.pricing import calculate_order_price


app = FastAPI(
    title="DemoMart Customer Support API",
    description="Enhanced e-commerce API with AI support, delivery tracking and coupons",
    version="2.0.0"
)


# ------------------------------------
# CORS configuration
# ------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------
# Request schemas
# ------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1, max_length=100)


class CouponRequest(BaseModel):
    coupon_code: str = Field(min_length=1, max_length=50)


# ------------------------------------
# Helper: Format order information
# ------------------------------------

def format_order(order):

    return {
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "customer_name": (
            order.customer.name if order.customer else None
        ),

        # Product information
        "product_name": order.product_name,
        "price": order.price,
        "status": order.status,
        "tracking_number": order.tracking_number,

        # Booking location
        "booking_city": order.booking_city,
        "booking_latitude": order.booking_latitude,
        "booking_longitude": order.booking_longitude,

        # Warehouse information
        "warehouse_name": order.warehouse_name,
        "warehouse_city": order.warehouse_city,
        "warehouse_latitude": order.warehouse_latitude,
        "warehouse_longitude": order.warehouse_longitude,

        # Destination information
        "destination_address": order.destination_address,
        "destination_city": order.destination_city,
        "destination_latitude": order.destination_latitude,
        "destination_longitude": order.destination_longitude,

        # Delivery information
        "delivery_partner": order.delivery_partner,
        "estimated_delivery_date": order.estimated_delivery_date,

        # Pricing information
        "delivery_charge": order.delivery_charge or 0.0,
        "coupon_code": order.coupon_code,
        "discount_percentage": order.discount_percentage or 0.0,
        "discount_amount": order.discount_amount or 0.0,
        "final_amount": (
            order.final_amount
            if order.final_amount is not None
            else order.price + (order.delivery_charge or 0.0)
        )
    }


# ------------------------------------
# Home and health endpoints
# ------------------------------------

@app.get("/")
def home():

    return {
        "message": "DemoMart Customer Support API is running!",
        "status": "success",
        "version": "2.0.0"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ------------------------------------
# Chat endpoint
# ------------------------------------

@app.post("/api/chat")
def chat(request: ChatRequest):

    try:

        response = chat_with_agent(
            message=request.message,
            thread_id=request.session_id
        )

        return {
            "session_id": request.session_id,
            "message": request.message,
            "response": response,
            "status": "success"
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Agent failed to process the message: {str(error)}"
        )


# ------------------------------------
# Customers endpoint
# ------------------------------------

@app.get("/api/customers")
def get_customers(db: Session = Depends(get_db)):

    customers = db.query(Customer).order_by(
        Customer.customer_id
    ).all()

    return [
        {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone
        }
        for customer in customers
    ]


# ------------------------------------
# Orders endpoint
# ------------------------------------

@app.get("/api/orders")
def get_orders(db: Session = Depends(get_db)):

    orders = db.query(Order).order_by(
        Order.order_id.desc()
    ).all()

    return [
        format_order(order)
        for order in orders
    ]


# ------------------------------------
# Individual order details endpoint
# ------------------------------------

@app.get("/api/orders/{order_id}")
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return format_order(order)


# ------------------------------------
# Apply coupon endpoint
# ------------------------------------

@app.post("/api/orders/{order_id}/apply-coupon")
def apply_coupon(
    order_id: int,
    request: CouponRequest,
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    try:

        # Calculate from the original product price.
        # Reapplying a coupon will not compound discounts.

        pricing = calculate_order_price(
            product_price=order.price,
            delivery_charge=order.delivery_charge or 0.0,
            coupon_code=request.coupon_code
        )

        # Save coupon information in PostgreSQL.

        order.coupon_code = pricing["coupon_code"]
        order.discount_percentage = pricing["discount_percentage"]
        order.discount_amount = pricing["discount_amount"]
        order.final_amount = pricing["final_amount"]

        db.commit()
        db.refresh(order)

        return {
            "message": "Coupon applied successfully!",
            "status": "success",
            "order": format_order(order),
            "price_breakdown": pricing
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to apply coupon. Please try again."
        )


# ------------------------------------
# Support tickets endpoint
# ------------------------------------

@app.get("/api/tickets")
def get_tickets(db: Session = Depends(get_db)):

    tickets = db.query(SupportTicket).order_by(
        SupportTicket.ticket_id.desc()
    ).all()

    return [
        {
            "ticket_id": ticket.ticket_id,
            "customer_id": ticket.customer_id,
            "customer_name": (
                ticket.customer.name if ticket.customer else None
            ),
            "order_id": ticket.order_id,
            "issue": ticket.issue,
            "status": ticket.status
        }
        for ticket in tickets
    ]
