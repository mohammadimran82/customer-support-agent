
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, Order, SupportTicket
from app.agent import chat_with_agent


app = FastAPI(
    title="DemoMart Customer Support API",
    description="FastAPI backend for the LangGraph customer support agent",
    version="1.0.0"
)


# Allow frontend connections.
# Streamlit makes server-side API requests, but CORS
# is useful if another browser-based frontend is added.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------
# Request schema
# ------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1, max_length=100)


# ------------------------------------
# Home and health endpoints
# ------------------------------------

@app.get("/")
def home():
    return {
        "message": "DemoMart Customer Support API is running!",
        "status": "success"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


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
        {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "customer_name": (
                order.customer.name if order.customer else None
            ),
            "product_name": order.product_name,
            "price": order.price,
            "status": order.status,
            "tracking_number": order.tracking_number
        }
        for order in orders
    ]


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
