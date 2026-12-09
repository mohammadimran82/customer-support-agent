
from datetime import date, timedelta

from app.database import SessionLocal
from app.models import Order


# Simulated Indian warehouse and delivery routes.
# Coordinates are approximate city-center coordinates.

DELIVERY_ROUTES = [
    {
        "booking_city": "Hyderabad",
        "booking_latitude": 17.3850,
        "booking_longitude": 78.4867,
        "warehouse_name": "DemoMart Bengaluru Hub",
        "warehouse_city": "Bengaluru",
        "warehouse_latitude": 12.9716,
        "warehouse_longitude": 77.5946,
        "destination_city": "Hyderabad",
        "destination_latitude": 17.3850,
        "destination_longitude": 78.4867,
        "delivery_partner": "Delhivery",
        "delivery_charge": 50.0,
    },
    {
        "booking_city": "Chennai",
        "booking_latitude": 13.0827,
        "booking_longitude": 80.2707,
        "warehouse_name": "DemoMart Chennai Hub",
        "warehouse_city": "Chennai",
        "warehouse_latitude": 13.0827,
        "warehouse_longitude": 80.2707,
        "destination_city": "Hyderabad",
        "destination_latitude": 17.3850,
        "destination_longitude": 78.4867,
        "delivery_partner": "Blue Dart",
        "delivery_charge": 65.0,
    },
    {
        "booking_city": "Mumbai",
        "booking_latitude": 19.0760,
        "booking_longitude": 72.8777,
        "warehouse_name": "DemoMart Mumbai Hub",
        "warehouse_city": "Mumbai",
        "warehouse_latitude": 19.0760,
        "warehouse_longitude": 72.8777,
        "destination_city": "Pune",
        "destination_latitude": 18.5204,
        "destination_longitude": 73.8567,
        "delivery_partner": "DTDC",
        "delivery_charge": 45.0,
    },
    {
        "booking_city": "Bengaluru",
        "booking_latitude": 12.9716,
        "booking_longitude": 77.5946,
        "warehouse_name": "DemoMart Bengaluru Hub",
        "warehouse_city": "Bengaluru",
        "warehouse_latitude": 12.9716,
        "warehouse_longitude": 77.5946,
        "destination_city": "Chennai",
        "destination_latitude": 13.0827,
        "destination_longitude": 80.2707,
        "delivery_partner": "Ecom Express",
        "delivery_charge": 55.0,
    },
]


def seed_delivery_data():
    db = SessionLocal()

    try:
        orders = (
            db.query(Order)
            .order_by(Order.order_id)
            .all()
        )

        if not orders:
            print("No orders found. Nothing to update.")
            return

        today = date.today()

        for index, order in enumerate(orders):
            # Preserve existing delivery data when this script
            # is executed again.
            if (
                order.booking_city
                and order.warehouse_city
                and order.destination_city
                and order.delivery_partner
            ):
                print(
                    f"Order {order.order_id}: "
                    "delivery information already exists."
                )
                continue

            route = DELIVERY_ROUTES[
                index % len(DELIVERY_ROUTES)
            ]

            for field, value in route.items():
                if getattr(order, field) is None:
                    setattr(order, field, value)

            if order.destination_address is None:
                order.destination_address = (
                    f"Demo delivery address, "
                    f"{route['destination_city']}"
                )

            if order.estimated_delivery_date is None:
                order.estimated_delivery_date = (
                    today + timedelta(days=4 + index)
                ).isoformat()

            if order.delivery_charge is None:
                order.delivery_charge = route["delivery_charge"]

            if order.discount_percentage is None:
                order.discount_percentage = 0.0

            if order.discount_amount is None:
                order.discount_amount = 0.0

            if order.final_amount is None:
                order.final_amount = (
                    order.price
                    + order.delivery_charge
                    - order.discount_amount
                )

            print(
                f"Prepared simulated delivery data "
                f"for order {order.order_id}"
            )

        db.commit()
        print("\nSimulated delivery data saved successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_delivery_data()
