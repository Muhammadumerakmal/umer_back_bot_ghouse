import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import Base, get_async_engine
import os
import anyio

os.environ["TESTING"] = "1"

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(autouse=True)
async def setup_database():
    engine = get_async_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="session", autouse=True)
def cleanup():
    # Will be executed before the first test
    yield
    # Will be executed after the last test
    if os.path.exists("./test.db"):
        os.remove("./test.db")

def test_create_user(client: TestClient):
    response = client.post(
        "/api/auth/register",
        json={"username": "testuser", "email": "testuser@example.com", "password": "password"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "testuser@example.com"
    assert "id" in data

def test_login_for_access_token(client: TestClient):
    # First, create a user
    client.post(
        "/api/auth/register",
        json={"username": "testuser2", "email": "testuser2@example.com", "password": "password"},
    )
    # Then, login
    response = client.post(
        "/api/auth/token",
        data={"username": "testuser2", "password": "password"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_get_chat_response(client: TestClient):
    # First, create a user and get a token
    client.post(
        "/api/auth/register",
        json={"username": "testuser3", "email": "testuser3@example.com", "password": "password"},
    )
    login_response = client.post(
        "/api/auth/token",
        data={"username": "testuser3", "password": "password"},
    )
    token = login_response.json()["access_token"]
    
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/api/chat/",
        headers=headers,
        json={"message": "Hello"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
