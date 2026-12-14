
import pytest

@pytest.fixture
def sample_products():
    return [
        {
            "product_id": "P101",
            "product_name": "Laptop",
            "category": "Electronics",
            "price": 55000,
            "quantity": 10,
            "min_stock": 5,
            "store_id": "S01",
        },
        {
            "product_id": "P102",
            "product_name": "Mouse",
            "category": "Electronics",
            "price": 500,
            "quantity": 50,
            "min_stock": 20,
            "store_id": "S01",
        },
        {
            "product_id": "P103",
            "product_name": "Keyboard",
            "category": "Electronics",
            "price": 1200,
            "quantity": 8,
            "min_stock": 10,
            "store_id": "S01",
        },
    ]
