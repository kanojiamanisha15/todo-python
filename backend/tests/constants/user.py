PAYLOAD = {
    "name": "John",
    "username": "john",
    "email": "john@test.com",
    "password": "123456"
}

DUPLICATE_USERNAME_PAYLOAD = {
    "name": "Mike",
    "username": "john",
    "email": "mike@gmail.com",
    "password": "123456"
}

DUPLICATE_EMAIL_PAYLOAD = {
    "name": "Mike",
    "username": "mike",
    "email": "john@test.com",
    "password": "123456"
}

LOGIN_PAYLOAD = {           #from first payload above
    "username": "john",
    "password": "123456"
}

LOGIN_INVALID_PASSWORD_PAYLOAD = {           #from first payload above
    "username": "john",
    "password": "wrongpassword"
}

SECOND_PAYLOAD = {
    "name": "Mike",
    "username": "mike",
    "email": "mike@test.com",
    "password": "123456"
}

SECOND_LOGIN_PAYLOAD = {
    "username": "mike",
    "password": "123456"
}