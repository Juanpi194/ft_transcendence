from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..schemas import UserResponse, UserSummary, UserProfile, UserUpdate
from ..models import User
from ..core.constants import SEARCH_MIN_CHARACTERS, SEARCH_MAX_CHARACTERS
from ..dependencies import get_current_user
from ..services.users import search_users, get_user_profile, update_profile
from ..database import get_db
from ..core.exceptions import UserNotFoundError, UsernameAlreadyUsedError
from ..http_errors import http_error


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
        raise http_error(e)
    return updated_user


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
        raise http_error(e)
    return UserProfile(
        id=profile.user.id, username=profile.user.username,
        avatar_url=profile.user.avatar_url,
        relationship=profile.relationship,
        friends_count=profile.friends_count
        )
