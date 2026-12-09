from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.security import (create_access_token,get_password_hash,verify_password)
from app.db.database import get
from app.models.user import User
from app.schemas.auth import Token,UserCreate,UserResponse
router=APIRouter(prefix="/auth",tags=["Authentication"])
@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate,db:Annotated[Session,Depends(get)]):
    existing_user=db.scalar(select(User).where(User.email==user_in.email))
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    new_user =User(
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
@router.post("/login",response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm,Depends()],
    db: Annotated[Session,Depends(get)],
) :
 user = db.scalar(select(User).where(User.email==form_data.username))
 if not user or not verify_password(form_data.password,user.password_hash):
    raise HTTPException(
       status_code=status.HTTP_401_UNAUTHORIZED,
       detail="Incorrect email or password",
       headers={"WWW-Authenticate": "Bearer"},
    )
 access_token =create_access_token(subject=user.user_id)
 return Token(access_token=access_token)
@router.get("/me",response_model=UserResponse)
def read_current_user(current_user: Annotated[User,Depends(get_current_user)]):
   return current_user
