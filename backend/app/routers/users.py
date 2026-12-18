from fastapi import APIRouter, Depends

from ..schemas import UserResponse
from ..models import User
from ..dependencies import get_current_user


PREFIX_ROUTE = "/users"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["users"])


@router.get("/me", status_code=200,
            response_model=UserResponse)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user
