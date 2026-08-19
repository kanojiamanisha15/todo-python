from api.client import api_client

def register_user(data:dict):
    return api_client.post(endpoint='/user/register', json=data)

def login_user(data:dict):
    return api_client.post(endpoint='/user/login', json=data)