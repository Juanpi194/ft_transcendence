from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..models import User
from ..dependencies import get_current_user
from ..core.exceptions import SocialError
from ..core.error_codes import http_status_for
from ..services.friends import send_friend_request, accept_friend_request, \
    reject_friend_request, cancel_friend_request, remove_friend, \
    get_friends, get_incoming_requests, get_outgoing_requests
from ..database import get_db
from ..schemas import UserSummary


PREFIX_ROUTE = "/friends"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["friends"])


def _http_error(e: SocialError) -> HTTPException:
    return HTTPException(status_code=http_status_for(e), detail=str(e))


@router.get("", status_code=200, response_model=list[UserSummary])
def list_friends(user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> list[User]:
    try:
        return get_friends(db, user.id)
    except SocialError as e:
        raise _http_error(e)


@router.delete("/{friend_id}", status_code=204)
def unfriend(friend_id: int,
             user: User = Depends(get_current_user),
             db: Session = Depends(get_db)) -> None:
    try:
        remove_friend(db, user.id, friend_id)
    except SocialError as e:
        raise _http_error(e)


@router.get("/requests/incoming", status_code=200,
            response_model=list[UserSummary])
def list_incoming_requests(user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)) -> list[User]:
    try:
        return get_incoming_requests(db, user.id)
    except SocialError as e:
        raise _http_error(e)


@router.get("/requests/outgoing", status_code=200,
            response_model=list[UserSummary])
def list_outgoing_requests(user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)) -> list[User]:
    try:
        return get_outgoing_requests(db, user.id)
    except SocialError as e:
        raise _http_error(e)


@router.post("/requests/{addressee_id}", status_code=200)
def send_request(addressee_id: int,
                 user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        friendship = send_friend_request(db, user.id, addressee_id)
    except SocialError as e:
        raise _http_error(e)
    return {"status": friendship.status}


@router.delete("/requests/{addressee_id}", status_code=204)
def cancel_request(addressee_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> None:
    try:
        cancel_friend_request(db, user.id, addressee_id)
    except SocialError as e:
        raise _http_error(e)


@router.post("/requests/{requester_id}/accept", status_code=200)
def accept_request(requester_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        friendship = accept_friend_request(db, user.id, requester_id)
    except SocialError as e:
        raise _http_error(e)
    return {"status": friendship.status}


@router.post("/requests/{requester_id}/reject", status_code=204)
def reject_request(requester_id: int,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)) -> None:
    try:
        reject_friend_request(db, user.id, requester_id)
    except SocialError as e:
        raise _http_error(e)
