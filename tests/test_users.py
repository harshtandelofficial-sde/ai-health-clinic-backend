from tests.utils import create_user_and_login

token = create_user_and_login(client)

response = client.get(
    "/patients/",
    headers={
        "Authorization": f"Bearer {token}"
    }
)

assert response.status_code == 200