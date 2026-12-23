from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..models import User
from ..dependencies import get_current_user
from ..core.exceptions import SocialError
from ..services.blocks import block_user, unblock_user, get_blocked_users
from ..database import get_db
from ..schemas import UserSummary
from ..http_errors import http_error


PREFIX_ROUTE = "/blocks"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["blocks"])


@router.post("/{blocked_id}", status_code=204)
def block(blocked_id: int,
          user: User = Depends(get_current_user),
          db: Session = Depends(get_db)) -> None:
    try:
        block_user(db, user.id, blocked_id)
    except SocialError as e:
        raise http_error(e)


@router.delete("/{blocked_id}", status_code=204)
def unblock(blocked_id: int,
            user: User = Depends(get_current_user),
            db: Session = Depends(get_db)) -> None:
    try:
        unblock_user(db, user.id, blocked_id)
    except SocialError as e:
        raise http_error(e)


@router.get("", status_code=200, response_model=list[UserSummary])
def list_blocked_users(user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)) -> list[User]:
    try:
        blocked_users = get_blocked_users(db, user.id)
    except SocialError as e:
        raise http_error(e)
    return blocked_users
