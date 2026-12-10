from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..models import User
from ..dependencies import get_current_user
from ..core.exceptions import SocialError
from ..services.follows import follow_user, unfollow_user, \
    accept_follow_request, reject_follow_request, get_pending_requests, \
    get_followers, get_followed_users
from ..services.friends import get_friends
from ..services.blocks import block_user, unblock_user, get_blocked_users
from ..database import get_db
from ..schemas import UserSummary


PREFIX_ROUTE = "/social"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["social"])


@router.post("/follow/{followed_id}", status_code=200)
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


@router.post("/accept_request/{requester_id}", status_code=200)
def accept_request(requester_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        follow = accept_follow_request(db, user.id, requester_id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"status": follow.status}


@router.delete("/reject_request/{requester_id}", status_code=204)
def reject_request(requester_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> None:
    try:
        reject_follow_request(db, user.id, requester_id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/requests", status_code=200,
            response_model=list[UserSummary])
def list_pending_requests(user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)) -> list[User]:
    try:
        requests = get_pending_requests(db, user.id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return requests


@router.get("/followers", status_code=200,
            response_model=list[UserSummary])
def list_followers(user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> list[User]:
    try:
        followers = get_followers(db, user.id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return followers


@router.get("/followed_users", status_code=200,
            response_model=list[UserSummary])
def list_followed_users(user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)) -> list[User]:
    try:
        followed_users = get_followed_users(db, user.id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return followed_users


@router.get("/friends", status_code=200,
            response_model=list[UserSummary])
def list_friends(user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> list[User]:
    try:
        friends = get_friends(db, user.id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return friends


@router.post("/block/{blocked_id}", status_code=204)
def block(blocked_id: int,
          user: User = Depends(get_current_user),
          db: Session = Depends(get_db)) -> None:
    try:
        block_user(db, user.id, blocked_id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/unblock/{blocked_id}", status_code=204)
def unblock(blocked_id: int,
            user: User = Depends(get_current_user),
            db: Session = Depends(get_db)) -> None:
    try:
        unblock_user(db, user.id, blocked_id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/blocks", status_code=200, response_model=list[UserSummary])
def list_blocked_users(user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)) -> list[User]:
    try:
        blocked_users = get_blocked_users(db, user.id)
    except SocialError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return blocked_users
