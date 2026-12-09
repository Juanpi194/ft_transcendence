from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import UserCreate, UserResponse, LoginRequest, LoginResponse
from ..services.users import register_user, authenticate_user
from ..core.exceptions import EmailAlreadyUsedError, UsernameAlreadyUsedError, \
    InvalidCredentialsError
from ..models import User
from ..core.security import create_access_token

TOKEN_TYPE = "bearer"
PREFIX_ROUTE = "/auth"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["auth"])


@router.post("/register", status_code=201, response_model=UserResponse)
def create_account(user: UserCreate, 
                   db: Session = Depends(get_db)) -> User:
    try:
        new_user = register_user(db, user.username, user.email, user.password)
    except (EmailAlreadyUsedError, UsernameAlreadyUsedError) as e:
        raise HTTPException(status_code=409, detail=str(e))
    return new_user


@router.post("/login", status_code=200, response_model=LoginResponse)
def login(login_request: LoginRequest,
          db: Session = Depends(get_db)) -> LoginResponse:
    try:
        user = authenticate_user(db, login_request.email,
                                 login_request.password)
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=401, detail=str(e))
    token = create_access_token(user.id)
    return LoginResponse(access_token=token, token_type=TOKEN_TYPE)
