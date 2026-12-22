from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .core.security import decode_token
from .core.exceptions import TokenError, InvalidTokenError
from .http_errors import http_error


bearer_scheme = HTTPBearer()


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
        db: Session = Depends(get_db)) -> User:
    try:
        user_id = decode_token(credentials.credentials)
    except TokenError as e:
        raise http_error(e)
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise http_error(InvalidTokenError("Invalid token."))
    return user
