import jwt
from fastapi import HTTPException, status, Request, Response
from sqlalchemy.orm import Session

from src.user.database_models import UserModel
from src.user.models import UserSchema, LoginSchema
from pwdlib import PasswordHash
from src.utils.mail import send_email

from src.utils.settings import settings
from datetime import datetime, timedelta        #datetime is used to generate current time, timedelta is used to add some time in minutes, hours, seconds etc to datetime
from src.user.constants import USERNAME_EXISTS, EMAIL_EXISTS, USER_NOT_EXISTS, INVALID_USER

from src.utils.logger import logger

password_hash = PasswordHash.recommended()

def get_password_hash(password):
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

async def register(data:UserSchema, db:Session, request:Request):

    is_username = db.query(UserModel).filter(UserModel.username == data.username).first()
    if is_username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=USERNAME_EXISTS)

    is_email = db.query(UserModel).filter(UserModel.email == data.email).first()
    if is_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=EMAIL_EXISTS)

    user_data = data
    user_data.password = get_password_hash(user_data.password)

    new_user = UserModel(**user_data.model_dump())        # table model schema used from database_models

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    success_message = "Registration successful"

    request.state.log_message = success_message

    #send email after registration                  No need to test real email sending in "Integration Test"
    if settings.SEND_EMAILS:
        try:
            await send_email([new_user.email])
            logger.info("Registration email sent | user_id=%s", new_user.id)
        except Exception:
            logger.exception("Failed to send registration email | user_id=%s", new_user.id)

    return {
        "message": success_message,
        "data": new_user
    }

def login(data:LoginSchema, db:Session, request:Request, response: Response):
    logger.info("Login attempt | username=%s", data.username)
    is_user = db.query(UserModel).filter(UserModel.username == data.username).first()
    if not is_user:
        logger.warning("Login failed - user not found | username=%s", data.username)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=USER_NOT_EXISTS)

    if not verify_password(data.password, is_user.password):
        logger.warning("Login failed - invalid password | user_id=%s", is_user.id)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=INVALID_USER)

    exp_time = datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    token = jwt.encode({"_id":is_user.id, "username":is_user.username, "exp":exp_time}, settings.SECRET_KEY, settings.ALGORITHM)

    success_message = "Login successful"

    request.state.log_message = success_message

    logger.info("User logged in successfully | user_id=%s", is_user.id)
    return {
        "message": success_message,
        "token":token
    }