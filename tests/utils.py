from fastapi.testclient import TestClient
import uuid

def create_user_and_login(client: TestClient):
    username = f"test_{uuid.uuid4().hex[:8]}"
    password = "password123"

    # Register
    client.post(
        "/users/register",
        json={
            "username": username,
            "password": password,
            "role": "admin"
        }
    )

    # Login
    response = client.post(
        "/users/login",
        params={
            "username": username,
            "password": password
        }
    )

    token = response.json()["access_token"]

    return token