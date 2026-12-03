from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import UserCreate, UserResponse
from ..services.users import register_user
from ..services.exceptions import MailAlreadyUsedError, UsernameAlreadyUsedError
from ..models import User

PREFIX_ROUTE = "/auth"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["register"])


@router.post("auth", status_code=201, response_model=UserResponse)
def create_account(user: UserCreate, 
                   db: Session = Depends(get_db)) -> User:
    try:
        new_user = register_user(db, user.username, user.email, user.password)
    except (MailAlreadyUsedError, UsernameAlreadyUsedError) as e:
        raise HTTPException(status_code=409, detail=str(e))
    return new_user
