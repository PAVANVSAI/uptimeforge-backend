from typing import Annotated
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.security import ALGORITHM,SECRET_KEY
from app.db.database import get
from app.models.user import User
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="auth/login")
def get_current_user(token: Annotated[str,Depends(oauth2_scheme)],db: Annotated[Session,Depends(get)]) -> User:
    credentials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        user_id =user_id
    except (InvalidTokenError,ValueError):
        raise credentials_exception
    user = db.scalar(select(User).where(User.user_id==int(user_id)))
    if user is None:
        raise credentials_exception
    return user
