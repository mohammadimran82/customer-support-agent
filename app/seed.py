
from app.database import engine, SessionLocal, Base
from app.models import Customer, Order, SupportTicket


def seed_database():
    # Create tables if they do not exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Avoid inserting duplicate sample data
        if db.query(Customer).first():
            print("Sample data already exists.")
            return

        customer1 = Customer(
            name="Rahul Sharma",
            email="rahul@example.com",
            phone="9876543210"
        )

        customer2 = Customer(
            name="Priya Kumar",
            email="priya@example.com",
            phone="9876543211"
        )

        db.add_all([customer1, customer2])
        db.flush()

        order1 = Order(
            customer_id=customer1.customer_id,
            product_name="Wireless Headphones",
            price=1999.00,
            status="Shipped",
            tracking_number="TRK10001"
        )

        order2 = Order(
            customer_id=customer1.customer_id,
            product_name="Smart Watch",
            price=2999.00,
            status="Delivered",
            tracking_number="TRK10002"
        )

        order3 = Order(
            customer_id=customer2.customer_id,
            product_name="Bluetooth Speaker",
            price=1499.00,
            status="Processing",
            tracking_number=None
        )

        db.add_all([order1, order2, order3])
        db.flush()

        ticket1 = SupportTicket(
            customer_id=customer1.customer_id,
            order_id=order1.order_id,
            issue="Customer wants an update on delivery.",
            status="Open"
        )

        db.add(ticket1)
        db.commit()

        print("Database tables created successfully!")
        print("Sample customers, orders, and tickets inserted!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
