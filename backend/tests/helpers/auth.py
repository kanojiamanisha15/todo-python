from fastapi import status

def register_user(test_client, payload):
    response = test_client.post("user/register", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()

def login_user(test_client, payload):
    response = test_client.post("user/login", json=payload)
    assert response.status_code == status.HTTP_200_OK
    return response.json()["token"]