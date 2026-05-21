from fastapi.testclient import TestClient
from app.main import app
from app.routers.users import users_db
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_users_db():
    """Clear the users database before each test"""
    users_db.clear()
    yield
    users_db.clear()

class TestUsers:
    def test_create_user_success(self):
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "password123",
            "phone": "+1234567890"
        }
        response = client.post("/users", json=user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
        assert data["email"] == user_data["email"]
        assert data["phone"] == user_data["phone"]
        # Password should not be returned
        assert "password" not in data

    def test_get_user_success(self):
        # First create a user
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "password123"
        }
        create_response = client.post("/users", json=user_data)
        user_id = create_response.json()["username"]
        
        # Then get the user (we need to get all users first or use a known ID)
        response = client.get("/users/1")
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]

    def test_get_user_not_found(self):
        response = client.get("/users/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    def test_delete_user_success(self):
        # First create a user
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "password123"
        }
        client.post("/users", json=user_data)
        
        # Then delete the user
        response = client.delete("/users/1")
        assert response.status_code == 204
        
        # Verify user is deleted
        response = client.get("/users/1")
        assert response.status_code == 404

    def test_delete_user_not_found(self):
        response = client.delete("/users/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    def test_create_user_validation_error(self):
        test_cases = [
            # Missing required fields
            {"username": "test"},  # Missing age, email, password
            # Age less than 18
            {
                "username": "testuser",
                "age": 15,
                "email": "test@example.com",
                "password": "password123"
            },
            # Invalid email
            {
                "username": "testuser",
                "age": 25,
                "email": "invalid-email",
                "password": "password123"
            },
            # Password too short
            {
                "username": "testuser",
                "age": 25,
                "email": "test@example.com",
                "password": "short"
            },
            # Password too long
            {
                "username": "testuser",
                "age": 25,
                "email": "test@example.com",
                "password": "thispasswordistoolong123"
            }
        ]
        
        for invalid_data in test_cases:
            response = client.post("/users", json=invalid_data)
            assert response.status_code == 422
            data = response.json()
            assert data["error_type"] == "ValidationError"
            assert "validation" in data["message"].lower()