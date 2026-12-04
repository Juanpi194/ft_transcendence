from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..models import User
from ..dependencies import get_current_user
from ..core.exceptions import SocialError
from ..services.follows import follow_user, unfollow_user
from ..database import get_db


PREFIX_ROUTE = "/social"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["social"])


@router.post("/follow/{followed_id}")
def follow(followed_id: int, 
           user: User = Depends(get_current_user), 
           db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        follow = follow_user(db, user.id, followed_id)
    except SocialError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"status": follow.status}


@router.delete("/unfollow/{followed_id}", status_code=204)
def unfollow(followed_id: int,
             user: User = Depends(get_current_user),
             db: Session = Depends(get_db)) -> None:
    try:
        unfollow_user(db, user.id, followed_id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
