from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..schemas import UserResponse, UserSummary, UserProfile, UserUpdate
from ..models import User
from ..core.constants import SEARCH_MIN_CHARACTERS, SEARCH_MAX_CHARACTERS
from ..dependencies import get_current_user
from ..services.accounts import make_account_public, make_account_private
from ..services.users import search_users, get_user_profile, update_profile
from ..database import get_db
from ..core.exceptions import UserNotFoundError, AccountAlreadyPrivateError, \
    AccountAlreadyPublicError, UsernameAlreadyUsedError


PREFIX_ROUTE = "/users"
router = APIRouter(prefix=PREFIX_ROUTE, tags=["users"])


@router.get("/me", status_code=200,
            response_model=UserResponse)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user


@router.patch("/me", status_code=200,
              response_model=UserResponse)
def update_me(new_data: UserUpdate,
              user: User = Depends(get_current_user),
              db: Session = Depends(get_db)) -> User:
    try:
        updated_user = update_profile(db, user.id,
                                      new_data.username,
                                      new_data.avatar_url)
    except UsernameAlreadyUsedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return updated_user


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


@router.get("/search", status_code=200, response_model=list[UserSummary])
def list_users(q: str = Query(min_length=SEARCH_MIN_CHARACTERS,
                              max_length=SEARCH_MAX_CHARACTERS),
               user: User = Depends(get_current_user),
               db: Session = Depends(get_db)) -> list[User]:
    users = search_users(db, user.id, q)
    return users


@router.get("/{target_id}", status_code=200, response_model=UserProfile)
def user_profile(target_id: int,
                 user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> UserProfile:
    try:
        profile = get_user_profile(db, user.id, target_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return UserProfile(
        id=profile.user.id, username=profile.user.username,
        avatar_url=profile.user.avatar_url,
        is_private=profile.user.is_private,
        relationship=profile.relationship,
        followers_count=profile.followers_count,
        following_count=profile.following_count)
