def calculate_stock_value(price, quantity):
    """
    Calculate the total value of product stock.

    Args:
        price: Price per unit.
        quantity: Available stock quantity.

    Returns:
        Total stock value.
    """
    return price * quantity


def classify_stock(quantity, min_stock):
    """
    Determine the current inventory status.

    Args:
        quantity: Available stock quantity.
        min_stock: Minimum required stock.

    Returns:
        Inventory status.
    """
    if quantity == 0:
        return "OUT_OF_STOCK"

    elif quantity <= min_stock:
        return "LOW_STOCK"

    else:
        return "AVAILABLE"
    

def calculate_total_inventory_value(products):
    """
    Calculate the total value of all products in inventory.

    Args:
        products: A list of dictionaries containing price and quantity.

    Returns:
        The total inventory value.
    """
    total_value = 0

    for product in products:
        total_value += calculate_stock_value(
            product["price"],
            product["quantity"]
        )

    return total_value


def calculate_average_price(products):
    """Calculate the average selling price of products."""

    if not products:
        return 0

    total_price = sum(
        product["price"] for product in products
    )

    return total_price / len(products)


def calculate_total_quantity(products):
    """Calculate the total number of available units."""

    return sum(
        product["quantity"] for product in products
    )


def calculate_category_value(products):
    """Calculate inventory value for each category."""

    category_values = {}

    for product in products:
        category = product["category"]

        stock_value = calculate_stock_value(
            product["price"],
            product["quantity"]
        )

        if category not in category_values:
            category_values[category] = 0

        category_values[category] += stock_value

    return category_values


def calculate_inventory_summary(products):
    """Generate an overall inventory summary."""

    return {
        "total_products": len(products),
        "total_quantity": calculate_total_quantity(products),
        "total_inventory_value": calculate_total_inventory_value(products),
        "average_price": calculate_average_price(products),
        "category_values": calculate_category_value(products)
    }
