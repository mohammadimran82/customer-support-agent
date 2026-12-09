
from sqlalchemy import inspect, text

from app.database import engine


NEW_COLUMNS = {
    "booking_city": "VARCHAR(100)",
    "booking_latitude": "DOUBLE PRECISION",
    "booking_longitude": "DOUBLE PRECISION",
    "warehouse_name": "VARCHAR(150)",
    "warehouse_city": "VARCHAR(100)",
    "warehouse_latitude": "DOUBLE PRECISION",
    "warehouse_longitude": "DOUBLE PRECISION",
    "destination_address": "TEXT",
    "destination_city": "VARCHAR(100)",
    "destination_latitude": "DOUBLE PRECISION",
    "destination_longitude": "DOUBLE PRECISION",
    "delivery_partner": "VARCHAR(100)",
    "estimated_delivery_date": "VARCHAR(30)",
    "delivery_charge": "DOUBLE PRECISION",
    "coupon_code": "VARCHAR(50)",
    "discount_percentage": "DOUBLE PRECISION",
    "discount_amount": "DOUBLE PRECISION",
    "final_amount": "DOUBLE PRECISION",
}


def migrate_orders():
    inspector = inspect(engine)

    if not inspector.has_table("orders"):
        raise RuntimeError(
            "The orders table does not exist. "
            "Check your database setup first."
        )

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("orders")
    }

    added_count = 0

    with engine.begin() as connection:
        for column_name, column_type in NEW_COLUMNS.items():
            if column_name in existing_columns:
                print(f"Already exists: {column_name}")
                continue

            connection.execute(
                text(
                    f"ALTER TABLE orders "
                    f"ADD COLUMN {column_name} {column_type}"
                )
            )

            print(f"Added: {column_name}")
            added_count += 1

    print("\nMigration completed.")
    print(f"New columns added: {added_count}")
    print("Existing orders and tickets were not deleted.")


if __name__ == "__main__":
    migrate_orders()
