
from pathlib import Path

from inventory.inventory_operations import (
    load_inventory,
    save_inventory,
    add_product,
    update_product,
    delete_product,
    search_product_by_id,
    search_product_by_name,
    filter_by_category,
    get_low_stock_products
)

from inventory.calculations import calculate_inventory_summary

from inventory.report_generator import generate_inventory_report


def display_menu():
    print("\n===== RETAIL INVENTORY MANAGEMENT =====")
    print("1. View all products")
    print("2. Search product by ID")
    print("3. Search product by name")
    print("4. Add product")
    print("5. Update product")
    print("6. Delete product")
    print("7. Filter by category")
    print("8. View low-stock products")
    print("9. View inventory summary")
    print("10. Generate reports")
    print("0. Exit")


def display_products(products):
    if not products:
        print("No products found.")
        return

    for product in products:
        print(
            f"{product['product_id']} | "
            f"{product['product_name']} | "
            f"{product['category']} | "
            f"Price: {product['price']} | "
            f"Quantity: {product['quantity']}"
        )


def read_new_product():
    return {
        "product_id": input("Product ID: ").strip(),
        "product_name": input("Product name: ").strip(),
        "category": input("Category: ").strip(),
        "price": float(input("Price: ")),
        "quantity": int(input("Quantity: ")),
        "min_stock": int(input("Minimum stock: ")),
        "store_id": input("Store ID: ").strip()
    }


def main():
    project_dir = Path(__file__).resolve().parent

    inventory_file = project_dir / "data" / "inventory.csv"
    reports_dir = project_dir / "reports"

    try:
        products = load_inventory(inventory_file)
        print("Inventory loaded successfully.")

    except (OSError, ValueError) as error:
        print(f"Unable to load inventory: {error}")
        return

    while True:
        display_menu()

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":
                display_products(products)

            elif choice == "2":
                product_id = input("Enter product ID: ").strip()

                product = search_product_by_id(
                    products,
                    product_id
                )

                if product:
                    display_products([product])
                else:
                    print("Product not found.")

            elif choice == "3":
                name = input("Enter product name: ").strip()

                results = search_product_by_name(
                    products,
                    name
                )

                display_products(results)

            elif choice == "4":
                new_product = read_new_product()

                add_product(products, new_product)
                save_inventory(products, inventory_file)

                print("Product added successfully.")

            elif choice == "5":
                product_id = input("Enter product ID: ").strip()

                print("Leave a field blank to keep its current value.")

                product = search_product_by_id(
                    products,
                    product_id
                )

                if product is None:
                    print("Product not found.")
                    continue

                updates = {}

                price = input("New price: ").strip()
                quantity = input("New quantity: ").strip()
                min_stock = input("New minimum stock: ").strip()

                if price:
                    updates["price"] = float(price)

                if quantity:
                    updates["quantity"] = int(quantity)

                if min_stock:
                    updates["min_stock"] = int(min_stock)

                update_product(products, product_id, updates)
                save_inventory(products, inventory_file)

                print("Product updated successfully.")

            elif choice == "6":
                product_id = input("Enter product ID: ").strip()

                deleted = delete_product(products, product_id)
                save_inventory(products, inventory_file)

                print(
                    f"Deleted product: {deleted['product_name']}"
                )

            elif choice == "7":
                category = input("Enter category: ").strip()

                results = filter_by_category(
                    products,
                    category
                )

                display_products(results)

            elif choice == "8":
                low_stock = get_low_stock_products(products)

                print("\n===== LOW STOCK PRODUCTS =====")
                display_products(low_stock)

            elif choice == "9":
                summary = calculate_inventory_summary(products)

                print("\n===== INVENTORY SUMMARY =====")

                for key, value in summary.items():
                    print(f"{key}: {value}")

            elif choice == "10":
                reports = generate_inventory_report(
                    products,
                    reports_dir
                )

                print("Reports generated successfully.")

                for report_name, path in reports.items():
                    print(f"{report_name}: {path}")

            elif choice == "0":
                print("Exiting inventory application.")
                break

            else:
                print("Invalid choice. Please select a valid option.")

        except (ValueError, TypeError, OSError) as error:
            print(f"Operation failed: {error}")


if __name__ == "__main__":
    main()
