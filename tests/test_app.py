import unittest

from peewee import SqliteDatabase

from app import app
from db import ProductModel


class ProductApiTest(unittest.TestCase):
    """Each test runs against its own empty in-memory database."""

    def setUp(self):
        self.original_db = ProductModel._meta.database
        self.test_db = SqliteDatabase(":memory:")
        self.test_db.bind([ProductModel])
        self.test_db.connect()
        self.test_db.create_tables([ProductModel])
        self.client = app.test_client()

    def tearDown(self):
        self.test_db.close()
        self.original_db.bind([ProductModel])

    def add_product(self, name="Sugar", price=32):
        response = self.client.post("/api/products", json={"name": name, "price": price})
        self.assertEqual(response.status_code, 201)
        return response.get_json()["productId"]

    def test_list_is_empty_at_start(self):
        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_create_and_get_product(self):
        product_id = self.add_product("Milk", 32)
        response = self.client.get(f"/api/products/{product_id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"id": product_id, "name": "Milk", "price": 32})

    def test_create_without_price_is_rejected(self):
        response = self.client.post("/api/products", json={"name": "Milk"})
        self.assertEqual(response.status_code, 400)

    def test_update_product(self):
        product_id = self.add_product()
        response = self.client.patch(f"/api/products/{product_id}", json={"name": "Salt", "price": 19})
        self.assertEqual(response.status_code, 200)
        product = self.client.get(f"/api/products/{product_id}").get_json()
        self.assertEqual(product, {"id": product_id, "name": "Salt", "price": 19})

    def test_update_price_to_zero(self):
        product_id = self.add_product("Sugar", 32)
        response = self.client.patch(f"/api/products/{product_id}", json={"price": 0})
        self.assertEqual(response.status_code, 200)
        product = self.client.get(f"/api/products/{product_id}").get_json()
        self.assertEqual(product, {"id": product_id, "name": "Sugar", "price": 0})

    def test_delete_product(self):
        product_id = self.add_product()
        self.assertEqual(self.client.delete(f"/api/products/{product_id}").status_code, 200)
        self.assertEqual(self.client.get(f"/api/products/{product_id}").status_code, 404)

    def test_unknown_product_returns_404(self):
        self.assertEqual(self.client.get("/api/products/999").status_code, 404)


if __name__ == "__main__":
    unittest.main()
