from fastapi.testclient import TestClient
from app.main import app
import pytest

client = TestClient(app)

class TestCustomExceptions:
    def test_custom_exception_a(self):
        response = client.get("/trigger-exception-a")
        assert response.status_code == 400
        data = response.json()
        assert data["status_code"] == 400
        assert data["error_type"] == "CustomExceptionA"
        assert "custom exception A" in data["message"].lower()

    def test_custom_exception_b(self):
        response = client.get("/trigger-exception-b")
        assert response.status_code == 404
        data = response.json()
        assert data["status_code"] == 404
        assert data["error_type"] == "CustomExceptionB"
        assert "custom exception B" in data["message"].lower()

    def test_validation_error(self):
        invalid_user_data = {
            "username": "testuser",
            "age": 15,  # Invalid age (must be > 18)
            "email": "invalid-email",  # Invalid email
            "password": "short",  # Too short password
        }
        response = client.post("/users", json=invalid_user_data)
        assert response.status_code == 422
        data = response.json()
        assert "validation" in data["message"].lower()
        assert data["error_type"] == "ValidationError"

    def test_valid_user_creation(self):
        valid_user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "password123",
            "phone": "+1234567890"
        }
        response = client.post("/users", json=valid_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["age"] == 25
        assert data["email"] == "test@example.com"

class TestProducts:
    def test_create_product(self):
        product_data = {
            "title": "Test Product",
            "price": 19.99,
            "count": 100
        }
        response = client.post("/products/", json=product_data)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Product"
        assert data["price"] == 19.99
        assert data["count"] == 100
        assert data["description"] == "No description"

    def test_get_product_not_found(self):
        response = client.get("/products/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    def test_update_product(self):
        product_data = {
            "title": "Product to Update",
            "price": 29.99,
            "count": 50
        }
        create_response = client.post("/products/", json=product_data)
        product_id = create_response.json()["id"]
        
        update_data = {"description": "Updated description"}
        response = client.put(f"/products/{product_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "Updated description"