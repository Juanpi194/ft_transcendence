"""
Datos sencillos que usa el chat.

Nada de aquí sabe nada de la base de datos ni de FastAPI.
A los usuarios solo se les referencia por su id (users.id es un entero).
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ConversationType(str, Enum):
    DIRECT = "direct"
    GROUP = "group"


class MemberRole(str, Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


@dataclass
class Conversation:
    """Un chat privado (dos miembros) o un grupo."""
    id: int
    type: ConversationType
    created_by: int
    created_at: datetime
    name: str | None = None
    """Solo los grupos tienen nombre."""


@dataclass
class Member:
    """Un usuario dentro de una conversación."""
    conversation_id: int
    user_id: int
    joined_at: datetime
    role: MemberRole = MemberRole.MEMBER
    last_read_message_id: int | None = None


@dataclass(frozen=True)
class Message:
    id: int
    conversation_id: int
    sender_id: int
    content: str
    created_at: datetime
