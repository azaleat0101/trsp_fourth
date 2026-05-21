import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.routers.users import users_db
from faker import Faker

fake = Faker()

@pytest.fixture(autouse=True)
def clear_users_db():
    """Clear the users database before each test"""
    users_db.clear()
    yield
    users_db.clear()

@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

class TestUsersAsync:
    @pytest.mark.asyncio
    async def test_create_user_success(self, async_client):
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=19, max=80),
            "email": fake.email(),
            "password": fake.password(length=12),
            "phone": fake.phone_number()
        }
        
        response = await async_client.post("/users", json=user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
        assert data["email"] == user_data["email"]
        assert "password" not in data

    @pytest.mark.asyncio
    async def test_get_user_success(self, async_client):
        # Create a user first
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=19, max=80),
            "email": fake.email(),
            "password": fake.password(length=12)
        }
        await async_client.post("/users", json=user_data)
        
        # Get the user
        response = await async_client.get("/users/1")
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
        assert data["email"] == user_data["email"]

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, async_client):
        response = await async_client.get("/users/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_delete_user_success(self, async_client):
        # Create a user
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=19, max=80),
            "email": fake.email(),
            "password": fake.password(length=12)
        }
        await async_client.post("/users", json=user_data)
        
        # Delete the user
        response = await async_client.delete("/users/1")
        assert response.status_code == 204
        
        # Verify deletion
        response = await async_client.get("/users/1")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, async_client):
        response = await async_client.delete("/users/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_validation_errors(self, async_client):
        # Test with boundary values
        test_cases = [
            # Age exactly 18 (should fail, must be > 18)
            {
                "username": fake.user_name(),
                "age": 18,
                "email": fake.email(),
                "password": fake.password(length=12)
            },
            # Age exactly 19 (should pass)
            {
                "username": fake.user_name(),
                "age": 19,
                "email": fake.email(),
                "password": fake.password(length=12)
            },
            # Password exactly 8 characters (should pass)
            {
                "username": fake.user_name(),
                "age": 25,
                "email": fake.email(),
                "password": "a" * 8
            },
            # Password exactly 16 characters (should pass)
            {
                "username": fake.user_name(),
                "age": 25,
                "email": fake.email(),
                "password": "a" * 16
            },
            # Password 7 characters (should fail)
            {
                "username": fake.user_name(),
                "age": 25,
                "email": fake.email(),
                "password": "a" * 7
            },
            {
                "username": fake.user_name(),
                "age": 25,
                "email": fake.email(),
                "password": "a" * 17
            }
        ]
        
        expected_results = [422, 201, 201, 201, 422, 422]
        
        for test_case, expected_status in zip(test_cases, expected_results):
            response = await async_client.post("/users", json=test_case)
            assert response.status_code == expected_status
            if expected_status == 422:
                data = response.json()
                assert data["error_type"] == "ValidationError"