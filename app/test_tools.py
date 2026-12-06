
from app.agent_tools import (
    track_order,
    create_support_ticket,
    escalate_to_human
)

from app.database import SessionLocal
from app.models import SupportTicket


def test_order_tracking():

    print("\n========== ORDER TRACKING ==========")

    result = track_order.invoke({"order_id": 1})

    print(result)


def test_ticket_creation():

    print("\n========== TICKET CREATION ==========")

    result = create_support_ticket.invoke({
        "customer_id": 1,
        "order_id": 1,
        "issue": "Customer reports that the product is damaged."
    })

    print(result)

    # Find the ticket we just created
    db = SessionLocal()

    try:
        ticket = (
            db.query(SupportTicket)
            .filter_by(customer_id=1)
            .order_by(SupportTicket.ticket_id.desc())
            .first()
        )

        if ticket:
            print("\n========== HUMAN ESCALATION ==========")

            escalation_result = escalate_to_human.invoke({
                "ticket_id": ticket.ticket_id,
                "reason": "Customer reports a damaged product."
            })

            print(escalation_result)

    finally:
        db.close()


if __name__ == "__main__":

    test_order_tracking()

    test_ticket_creation()
