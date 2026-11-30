from pwdlib import PasswordHash


_pwd_hash = PasswordHash.recommended()


def hash_password(pwd: str) -> str:
    return _pwd_hash.hash(pwd)


def verify_password(pwd: str, hashed_pwd: str) -> bool:
    return _pwd_hash.verify(pwd, hashed_pwd)
