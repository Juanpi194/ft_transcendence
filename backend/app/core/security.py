import time

from pwdlib import PasswordHash
import jwt

from .config import settings
from .exceptions import ExpiredTokenError, InvalidTokenError


_pwd_hash = PasswordHash.recommended()


def hash_password(pwd: str) -> str:
    return _pwd_hash.hash(pwd)


def verify_password(pwd: str, hashed_pwd: str) -> bool:
    return _pwd_hash.verify(pwd, hashed_pwd)


def create_access_token(user_id: int) -> str:
    token_dict = {"sub": str(user_id),
                  "exp": int(time.time() + settings.token_expire_minutes * 60)}
    return jwt.encode(token_dict, settings.token_secret_key,
                      settings.token_algorithm)


def decode_token(token: str) -> int:
    """
    Returns user_id if the token is valid.
    Raises ExpiredSignatureError and InvalidTokenError (both are TokenError).
    """
    try:
        token_dict = jwt.decode(token, key=settings.token_secret_key,
                                algorithms=[settings.token_algorithm])
    except jwt.ExpiredSignatureError:
        raise ExpiredTokenError("Token expired.")
    except jwt.InvalidTokenError:
        raise InvalidTokenError("Invalid token.")
    try:
        user_id = int(token_dict["sub"])
    except (ValueError, KeyError):
        raise InvalidTokenError("Invalid token.")
    return user_id
