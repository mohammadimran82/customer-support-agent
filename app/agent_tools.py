
import logging

from langchain_core.tools import tool

from app.database import SessionLocal
from app.models import Customer, Order, SupportTicket


logger = logging.getLogger(__name__)


# ==========================================
# TOOL 1: ORDER TRACKING
# ==========================================

@tool
def track_order(order_id: int) -> str:
    """
    Find an order using its order ID.
    Returns product name, price, delivery status,
    tracking number, and customer name.
    """

    db = SessionLocal()

    try:
        order = (
            db.query(Order)
            .filter(Order.order_id == order_id)
            .first()
        )

        if not order:
            return f"No order found with ID {order_id}."

        customer = (
            db.query(Customer)
            .filter(Customer.customer_id == order.customer_id)
            .first()
        )

        return (
            f"Order ID: {order.order_id}\n"
            f"Customer: {customer.name if customer else 'Unknown'}\n"
            f"Product: {order.product_name}\n"
            f"Price: Rs. {order.price}\n"
            f"Status: {order.status}\n"
            f"Tracking Number: "
            f"{order.tracking_number or 'Not available yet'}"
        )

    except Exception:
        logger.exception(
            "Order tracking failed for order_id=%s",
            order_id
        )
        db.rollback()
        return "Unable to retrieve order details right now. Please try again later."

    finally:
        db.close()


# ==========================================
# TOOL 2: SUPPORT TICKET CREATION
# ==========================================

@tool
def create_support_ticket(
    customer_id: int,
    issue: str,
    order_id: int = None
) -> str:
    """
    Create a support ticket for a customer complaint.
    Requires a valid customer ID and issue description.
    An order ID can optionally be provided.
    """

    db = SessionLocal()

    try:
        customer = (
            db.query(Customer)
            .filter(Customer.customer_id == customer_id)
            .first()
        )

        if not customer:
            return f"Customer {customer_id} does not exist."

        if not issue or not issue.strip():
            return "Issue description cannot be empty."

        if order_id is not None:
            order = (
                db.query(Order)
                .filter(
                    Order.order_id == order_id,
                    Order.customer_id == customer_id
                )
                .first()
            )

            if not order:
                return (
                    "Order not found or does not belong "
                    "to this customer."
                )

        ticket = SupportTicket(
            customer_id=customer_id,
            order_id=order_id,
            issue=issue,
            status="Open"
        )

        db.add(ticket)
        db.commit()
        db.refresh(ticket)

        return (
            "Support ticket created successfully!\n"
            f"Ticket ID: {ticket.ticket_id}\n"
            f"Customer: {customer.name}\n"
            f"Issue: {ticket.issue}\n"
            f"Status: {ticket.status}"
        )

    except Exception:
        logger.exception(
            "Ticket creation failed for customer_id=%s",
            customer_id
        )
        db.rollback()
        return "Unable to create your support ticket right now. Please try again later."

    finally:
        db.close()


# ==========================================
# TOOL 3: HUMAN ESCALATION
# ==========================================

@tool
def escalate_to_human(ticket_id: int, reason: str) -> str:
    """
    Escalate an existing support ticket to a human agent.
    Changes the ticket status to Escalated and records
    the escalation reason.
    """

    db = SessionLocal()

    try:
        if not reason or not reason.strip():
            return "Please provide an escalation reason."

        ticket = (
            db.query(SupportTicket)
            .filter(SupportTicket.ticket_id == ticket_id)
            .first()
        )

        if not ticket:
            return f"Ticket {ticket_id} does not exist."

        if ticket.status == "Escalated":
            return f"Ticket {ticket_id} is already escalated."

        ticket.status = "Escalated"
        ticket.issue += f"\nEscalation reason: {reason}"

        db.commit()

        return (
            "Ticket successfully escalated to human support!\n"
            f"Ticket ID: {ticket.ticket_id}\n"
            f"Status: {ticket.status}\n"
            f"Reason: {reason}"
        )

    except Exception:
        logger.exception(
            "Ticket escalation failed for ticket_id=%s",
            ticket_id
        )
        db.rollback()
        return "Unable to escalate your ticket right now. Please try again later."

    finally:
        db.close()


# ==========================================
# REGISTER ALL TOOLS
# ==========================================

SUPPORT_TOOLS = [
    track_order,
    create_support_ticket,
    escalate_to_human
]
