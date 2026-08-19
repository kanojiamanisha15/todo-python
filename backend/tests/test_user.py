#this file should be starts with "test"
# no need to import testClint because pytest automatically test_client from our conftest file
#test_client is a fixture
# follow AAA pattern =arrange, act, assert
import jwt

from src.user.database_models import UserModel
from src.utils.settings import settings
from fastapi import status

# Arrange
from tests.constants.user import PAYLOAD, DUPLICATE_USERNAME_PAYLOAD, DUPLICATE_EMAIL_PAYLOAD, LOGIN_PAYLOAD, LOGIN_INVALID_PASSWORD_PAYLOAD
from src.user.controller import verify_password
from src.user.constants import USERNAME_EXISTS, USER_NOT_EXISTS, EMAIL_EXISTS, INVALID_USER

def test_register(test_client, db_session):

    # Act
    response = test_client.post(
        "/user/register",
        json=PAYLOAD
    )

    # Assert
    assert response.status_code == status.HTTP_201_CREATED

    user  = db_session.query(UserModel).filter(UserModel.username == PAYLOAD["username"]).first()

    assert user is not None
    assert user.id > 0

    data = response.json()["data"]

    assert data["name"] == PAYLOAD["name"]
    assert data["username"] == PAYLOAD["username"]
    assert data["email"] == PAYLOAD["email"]
    assert user.password != PAYLOAD["password"]
    assert verify_password(PAYLOAD["password"], user.password)

def test_register_duplicate_username(test_client, registered_user):
    #Duplicate username
    duplicate_response = test_client.post(
        "/user/register",
        json=DUPLICATE_USERNAME_PAYLOAD          #having same username
    )

    assert duplicate_response.status_code == status.HTTP_400_BAD_REQUEST
    assert duplicate_response.json()["detail"] == USERNAME_EXISTS


def test_register_duplicate_email(test_client, registered_user):
    # Duplicate email
    duplicate_response = test_client.post(
        "/user/register",
        json=DUPLICATE_EMAIL_PAYLOAD    # having same email
    )

    assert duplicate_response.status_code == status.HTTP_400_BAD_REQUEST
    assert duplicate_response.json()["detail"] == EMAIL_EXISTS

def test_login_success(test_client, registered_user):            #if user exists
    #registration already done from fixtures
    #Login
    login_response = test_client.post(
        "/user/login",
        json=LOGIN_PAYLOAD
    )

    assert login_response.status_code == status.HTTP_200_OK

    body = login_response.json()

    assert "token" in body
    assert isinstance(body["token"], str)

    payload_body = jwt.decode(body["token"], settings.SECRET_KEY, algorithms=settings.ALGORITHM)

    assert payload_body["username"] == PAYLOAD["username"]
    assert payload_body["_id"] > 0

def test_login_invalid_password(test_client, registered_user):

    response = test_client.post(
        "/user/login",
        json=LOGIN_INVALID_PASSWORD_PAYLOAD
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == INVALID_USER

def test_login_user_not_found(test_client):        #if user not exists
    response = test_client.post(
        "/user/login",
        json=LOGIN_PAYLOAD
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == USER_NOT_EXISTS

def test_login_missing_username(test_client):
    response = test_client.post(
        "/user/login",
        json={
            "password": LOGIN_PAYLOAD["password"]
        }
    )

    body = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT      #status code of unprocessable content is 422, when the field is required & is missing, & validation not done in controller
    assert body["errors"][0]["field"] == "username"

    #when validation not done in main.py with RequestValidationError from fastapi.exceptions

    # assert body["detail"][0]["loc"] == ["body", "username"]
    # assert body["detail"][0]["type"] == "missing"

def test_login_missing_password(test_client):
    response = test_client.post("/user/login", json={"username": LOGIN_PAYLOAD["username"]})

    body = response.json()

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT      #status code of unprocessable content is 422, when the field is required & is missing
    assert body["errors"][0]["field"] == "password"