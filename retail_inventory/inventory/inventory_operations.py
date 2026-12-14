
import csv
from inventory.validators import (
    validate_product,
    validate_inventory
)
from pathlib import Path


REQUIRED_COLUMNS = {
    "product_id",
    "product_name",
    "category",
    "price",
    "quantity",
    "min_stock",
    "store_id"
}


def load_inventory(file_path):
    """
    Load product records from a CSV file.

    Args:
        file_path: Path to the inventory CSV file.

    Returns:
        A list of product dictionaries.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If the CSV structure or product data is invalid.
    """

    products = []

    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        # Check whether the CSV contains a header.
        if reader.fieldnames is None:
            raise ValueError("Inventory CSV is empty or missing its header.")

        # Check required columns.
        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames)

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {sorted(missing_columns)}"
            )

        # Read each product row.
        for row_number, row in enumerate(reader, start=2):

            try:
                # Check for extra values without column names.
                if None in row:
                    raise ValueError("Row contains unexpected extra values.")

                # Convert CSV strings into appropriate data types.
                product = {
                    "product_id": row["product_id"].strip(),
                    "product_name": row["product_name"].strip(),
                    "category": row["category"].strip(),
                    "price": float(row["price"]),
                    "quantity": int(row["quantity"]),
                    "min_stock": int(row["min_stock"]),
                    "store_id": row["store_id"].strip()
                }

                # Basic validation.
                if not product["product_id"]:
                    raise ValueError("Product ID cannot be empty.")

                if not product["product_name"]:
                    raise ValueError("Product name cannot be empty.")

                if product["price"] <= 0:
                    raise ValueError("Price must be greater than zero.")

                if product["quantity"] < 0:
                    raise ValueError("Quantity cannot be negative.")

                if product["min_stock"] < 0:
                    raise ValueError("Minimum stock cannot be negative.")

                
                validate_product(product)
                products.append(product)

            except (ValueError, TypeError) as error:
                raise ValueError(
                    f"Invalid inventory data at CSV row {row_number}: {error}"
                ) from error

    if not products:
        raise ValueError("Inventory contains no product records.")

    validate_inventory(products)
    return products


def search_product_by_id(products, product_id):
    """
    Find a product using its ID.
    """

    for product in products:
        if product["product_id"] == product_id:
            return product

    return None

def search_product_by_name(products, product_name):
    """
    Find products by name, ignoring letter case.
    """

    search_name = product_name.strip().lower()

    return [
        product
        for product in products
        if search_name in product["product_name"].lower()
    ]

def filter_by_category(products, category):
    """
    Return all products belonging to a category.
    """

    return [
        product
        for product in products
        if product["category"].lower() == category.strip().lower()
    ]

def get_low_stock_products(products):
    """
    Return products that need restocking.

    Includes both LOW_STOCK and OUT_OF_STOCK.
    """

    return [
        product
        for product in products
        if product["quantity"] <= product["min_stock"]
    ]

def group_products_by_category(products):
    """
    Group products into a dictionary by category.
    """

    grouped_products = {}

    for product in products:
        category = product["category"]

        if category not in grouped_products:
            grouped_products[category] = []

        grouped_products[category].append(product)

    return grouped_products

def calculate_inventory_statistics(products):
    """
    Calculate basic inventory statistics.
    """

    total_products = len(products)

    total_quantity = sum(
        product["quantity"] for product in products
    )

    total_value = sum(
        product["price"] * product["quantity"]
        for product in products
    )

    low_stock_count = len(get_low_stock_products(products))

    return {
        "total_products": total_products,
        "total_quantity": total_quantity,
        "total_inventory_value": total_value,
        "low_stock_count": low_stock_count
    }



def add_product(products, new_product):
    """
    Add a new product to inventory.

    Returns:
        True when the product is successfully added.
    """

    # Validate the new product.
    validate_product(new_product)

    # Check for duplicate product ID.
    existing_ids = {
        product["product_id"] for product in products
    }

    if new_product["product_id"] in existing_ids:
        raise ValueError(
            f"Product ID already exists: {new_product['product_id']}"
        )

    products.append(new_product)

    return True



def update_product(products, product_id, updates):
    """
    Update selected fields of an existing product.

    Returns:
        The updated product dictionary.
    """

    allowed_fields = {
        "product_name",
        "category",
        "price",
        "quantity",
        "min_stock",
        "store_id"
    }

    product = search_product_by_id(products, product_id)

    if product is None:
        raise ValueError(f"Product not found: {product_id}")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Fields cannot be updated: {sorted(invalid_fields)}"
        )

    # Work on a copy so failed validation doesn't change the original.
    updated_product = product.copy()
    updated_product.update(updates)

    validate_product(updated_product)

    # Apply changes only after validation succeeds.
    product.update(updates)

    return product




def delete_product(products, product_id):
    """
    Delete a product using its ID.

    Returns:
        The deleted product.
    """

    product = search_product_by_id(products, product_id)

    if product is None:
        raise ValueError(f"Product not found: {product_id}")

    products.remove(product)

    return product



def save_inventory(products, file_path):
    """
    Save inventory records to a CSV file.
    """

    file_path = Path(file_path)

    # Ensure the parent directory exists.
    file_path.parent.mkdir(parents=True, exist_ok=True)

    # Validate the complete inventory before saving.
    validate_inventory(products)

    with file_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=REQUIRED_COLUMNS
        )

        writer.writeheader()
        writer.writerows(products)

    return True
