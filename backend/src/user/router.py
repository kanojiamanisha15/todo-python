from fastapi import APIRouter, Depends, status, Request, Response
from sqlalchemy.orm import Session

from src.user import controller
from src.user.models import UserSchema, LoginSchema, UserResponseSchema
from src.utils.db import get_db
from src.utils.helpers import is_authenticated

user_router = APIRouter(prefix="/user")

@user_router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data:UserSchema, request: Request, db:Session = Depends(get_db)):
    return await controller.register(data, db, request)

@user_router.post("/login", status_code=status.HTTP_200_OK)
def login(data:LoginSchema, response:Response, request: Request, db:Session = Depends(get_db)):
    return controller.login(data, db, request, response)

# @user_router.get("/is_auth", status_code=status.HTTP_200_OK, response_model=UserResponseSchema)
# def is_auth(request:Request, db:Session = Depends(get_db)):
#     return is_authenticated(request, db)