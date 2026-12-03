import time

from pwdlib import PasswordHash
import jwt

from .config import settings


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
