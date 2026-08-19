#think of this file as main.py but only for testing
#pytest automatically loads this file

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from src.utils.db import get_db, Base
from src.utils.settings import settings
from tests.constants.user import PAYLOAD, LOGIN_PAYLOAD, SECOND_PAYLOAD, SECOND_LOGIN_PAYLOAD
from tests.helpers.auth import register_user, login_user
import shutil
from pathlib import Path

test_db_url=settings.TEST_DATABASE_URL

settings.SEND_EMAILS = False            #not to be send in integration test

settings.UPLOAD_DIR = "tests/uploads"
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

#another db, another engine
engine = create_engine(test_db_url, connect_args={"check_same_thread": False})     # SQLite objects created in one thread cannot be used in another thread so we disable that restriction

#another session for testing
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(engine)
#this line shall create the tables according to the db models file. or if any table exists already, its just skips that table creation
#on the basis of metadata, we can access the tables

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

# 👇 Override the dependency here
app.dependency_overrides[get_db] = override_get_db
# FastAPI silently swaps get_db() for override_get_db() only during tests

# Request
#    ↓
# Depends(get_db)
#    ↓
# FastAPI checks dependency_overrides
#    ↓
# override_get_db()
#    ↓
# test database

@pytest.fixture
def test_client():
    Base.metadata.create_all(engine)
    # this line shall create the tables according to the db models file. or if any table exists already, its just skips that table creation
    # on the basis of metadata, we can access the tables
    with TestClient(app) as client:         #we inserted fresh client inside this fixture because every tests gets fresh client
        yield client

    Base.metadata.drop_all(bind=engine)

    shutil.rmtree(settings.UPLOAD_DIR, ignore_errors=True)

@pytest.fixture
def db_session():       #so that we can inject db_session (new session) into any test
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

# tests
#       ↓
# conftest.py
#       ↓
# Create Test Database
#       ↓
# Override get_db()
#       ↓
# Create TestClient
#       ↓
# Run tests
#       ↓
# Clear override
#       ↓
# Drop tables
#       ↓
# Back to real DB

@pytest.fixture
def registered_user(test_client):
    return register_user(test_client, PAYLOAD)

@pytest.fixture
def second_register_user(test_client):
    return register_user(test_client, SECOND_PAYLOAD)

#Needs to register user before a test begins if passing as parameter (registered_user) in a test

# Test
#    │
# needs registered_user
#    │
# pytest
#    │
# runs fixture
#    │
# POST /user/register
#    │
# user created
#    │
# returns response
#    │
# continues test

@pytest.fixture
def auth_token(test_client, registered_user):       #pytest automatically calls registered_user before auth_token called
    return login_user(test_client, LOGIN_PAYLOAD)

@pytest.fixture
def second_auth_token(test_client, second_register_user):
    return login_user(test_client, SECOND_LOGIN_PAYLOAD)

# If we pass params auth_token in a test, pytest do like this

# I need auth_token.
# ↓
# auth_token needs registered_user.
# ↓
# Run registered_user.
# ↓
# User created.
# ↓
# Run auth_token.
# ↓
# Login succeeds.
# ↓
# JWT returned.
# ↓
# Run test.

@pytest.fixture
def auth_headers(auth_token):
    return {"Authorization": f"jwt {auth_token}"}           #returns token from auth_token

@pytest.fixture
def second_auth_headers(second_auth_token):
    return {"Authorization": f"jwt {second_auth_token}"}


TEST_FILES = Path("tests/files")

@pytest.fixture
def test_image():
    with open(TEST_FILES / "test.png", "rb") as image:
        yield image

@pytest.fixture
def test_pdf():
    with open(TEST_FILES / "test.pdf", "rb") as pdf:
        yield pdf

@pytest.fixture
def test_exe():
    with open(TEST_FILES / "test.exe", "rb") as exe:
        yield exe