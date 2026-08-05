from fastapi import Depends, HTTPException, Request, status
from src.utils.settings import settings
from src.user.database_models import UserModel
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session
import jwt
from src.utils.db import get_db

def is_authenticated(request: Request, db: Session = Depends(get_db)):
    try:
        token=request.headers.get("Authorization")
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        token=token.split(" ")[-1]

        data = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.ALGORITHM)

        user = db.query(UserModel).filter(UserModel.id==data.get("_id")).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

        #this line sets the user details to request.state
        request.state.user_id = user.id
        request.state.username = user.username

        return user
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")