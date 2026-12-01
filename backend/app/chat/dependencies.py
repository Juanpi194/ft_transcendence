"""
Lo que necesitan los endpoints del resto del proyecto.

El "login" sigue siendo TEMPORAL: cuando haya uno de verdad (con
contraseña y token), get_current_user_id tendrá que cambiar. Lo que ya
no hace es inventarse sus propios usuarios: el id siempre tiene que
existir en la tabla users real.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Block, User
from .memory import MemoryChatRepository
from .repository import ChatRepository


_repository = MemoryChatRepository()
_user_id_header = APIKeyHeader(
    name="X-User-Id", description="id de un usuario que exista en users")


def get_repository() -> ChatRepository:
    return _repository


def get_current_user_id(
        header: Annotated[str, Depends(_user_id_header)],
        db: Annotated[Session, Depends(get_db)]) -> int:
    """
    Login falso: se creea quien diga el header que eres, siempre que
    ese id exista en la tabla users. No usar nunca en la app real.
    """
    if not header.isdigit() or db.get(User, int(header)) is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return int(header)


def check_user_exists(db: Session, user_id: int) -> None:
    if db.get(User, user_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")


def check_not_blocked(db: Session, user_a: int, user_b: int) -> None:
    """
    Lanza 403 si alguno de los dos ha bloqueado al otro, en la tabla
    blocks real (la misma que usan follows/blocks fuera del chat).
    """
    if db.get(Block, (user_a, user_b)) is not None or \
            db.get(Block, (user_b, user_a)) is not None:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            "Blocked users can't interact")


Repository = Annotated[ChatRepository, Depends(get_repository)]
CurrentUserId = Annotated[int, Depends(get_current_user_id)]
DbSession = Annotated[Session, Depends(get_db)]
