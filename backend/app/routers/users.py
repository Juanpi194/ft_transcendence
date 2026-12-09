from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..schemas import UserResponse
from ..models import User
from ..dependencies import get_current_user
from ..services.accounts import make_account_public, make_account_private
from ..database import get_db
from ..core.exceptions import UserNotFoundError, AccountAlreadyPrivateError, \
    AccountAlreadyPublicError


PREFIX_ROUTE = "/users"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["users"])


@router.get("/me", status_code=200,
            response_model=UserResponse)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user


@router.post("/me/private", status_code=204)
def switch_to_private(user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)) -> None:
    try:
        make_account_private(db, user.id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except AccountAlreadyPrivateError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/me/public", status_code=204)
def switch_to_public(user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)) -> None:
    try:
        make_account_public(db, user.id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except AccountAlreadyPublicError as e:
        raise HTTPException(status_code=409, detail=str(e))
