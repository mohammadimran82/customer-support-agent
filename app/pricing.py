
from decimal import Decimal, ROUND_HALF_UP


AVAILABLE_COUPONS = {
    "DEMO20": Decimal("20")
}


def money(value):
    """Convert a value into a two-decimal monetary amount."""
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def calculate_order_price(
    product_price,
    delivery_charge=0,
    coupon_code=None
):
    """
    Calculate the order price.

    Coupon discount applies only to product price.
    Delivery charge is added after the discount.
    """

    product_price = money(product_price)
    delivery_charge = money(delivery_charge)

    if product_price < 0 or delivery_charge < 0:
        raise ValueError(
            "Product price and delivery charge cannot be negative."
        )

    discount_percentage = Decimal("0")
    discount_amount = Decimal("0")

    normalized_coupon = (
        coupon_code.strip().upper()
        if coupon_code and coupon_code.strip()
        else None
    )

    if normalized_coupon:
        if normalized_coupon not in AVAILABLE_COUPONS:
            raise ValueError("Invalid coupon code.")

        discount_percentage = AVAILABLE_COUPONS[
            normalized_coupon
        ]

        discount_amount = money(
            product_price
            * discount_percentage
            / Decimal("100")
        )

    final_amount = money(
        product_price
        + delivery_charge
        - discount_amount
    )

    return {
        "product_price": float(product_price),
        "delivery_charge": float(delivery_charge),
        "coupon_code": normalized_coupon,
        "discount_percentage": float(discount_percentage),
        "discount_amount": float(discount_amount),
        "final_amount": float(final_amount),
    }
