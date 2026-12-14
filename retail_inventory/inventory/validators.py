
def validate_product(product):
    """
    Validate an individual product dictionary.

    Returns:
        True if the product is valid.

    Raises:
        ValueError if any validation rule fails.
    """

    required_fields = [
        "product_id",
        "product_name",
        "category",
        "price",
        "quantity",
        "min_stock",
        "store_id"
    ]

    # Check required fields.
    for field in required_fields:
        if field not in product:
            raise ValueError(f"Missing required field: {field}")

    # Check text fields.
    text_fields = [
        "product_id",
        "product_name",
        "category",
        "store_id"
    ]

    for field in text_fields:
        if not isinstance(product[field], str) or not product[field].strip():
            raise ValueError(f"{field} must be a non-empty string.")

    # Check numeric fields.
    price = product["price"]
    quantity = product["quantity"]
    min_stock = product["min_stock"]

    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ValueError("Price must be numeric.")

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise ValueError("Quantity must be an integer.")

    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")

    if isinstance(min_stock, bool) or not isinstance(min_stock, int):
        raise ValueError("Minimum stock must be an integer.")

    if min_stock < 0:
        raise ValueError("Minimum stock cannot be negative.")

    return True



def validate_inventory(products):
    """
    Validate all products and ensure product IDs are unique.

    Returns:
        True if the inventory is valid.
    """

    seen_product_ids = set()

    for product in products:

        validate_product(product)

        product_id = product["product_id"]

        if product_id in seen_product_ids:
            raise ValueError(
                f"Duplicate product ID found: {product_id}"
            )

        seen_product_ids.add(product_id)

    return True
