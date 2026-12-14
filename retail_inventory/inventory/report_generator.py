
import json
from pathlib import Path

from inventory.calculations import calculate_inventory_summary
from inventory.inventory_operations import get_low_stock_products


def generate_inventory_report(products, output_dir):
    """
    Generate inventory summary, low-stock JSON,
    and readable text reports.
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    summary = calculate_inventory_summary(products)

    low_stock_products = get_low_stock_products(products)

    # 1. Save low-stock report as JSON.
    low_stock_file = output_dir / "low_stock_report.json"

    with low_stock_file.open("w", encoding="utf-8") as file:
        json.dump(
            low_stock_products,
            file,
            indent=4
        )

    # 2. Save inventory summary as text.
    summary_file = output_dir / "summary_report.txt"

    with summary_file.open("w", encoding="utf-8") as file:

        file.write("RETAIL INVENTORY SUMMARY\n")
        file.write("========================\n")

        file.write(
            f"Total Products: {summary['total_products']}\n"
        )

        file.write(
            f"Total Quantity: {summary['total_quantity']}\n"
        )

        file.write(
            f"Total Inventory Value: "
            f"{summary['total_inventory_value']:.2f}\n"
        )

        file.write(
            f"Average Product Price: "
            f"{summary['average_price']:.2f}\n"
        )

        file.write("\nCATEGORY VALUES\n")

        for category, value in summary["category_values"].items():
            file.write(f"{category}: {value:.2f}\n")

    return {
        "low_stock_report": low_stock_file,
        "summary_report": summary_file
    }
