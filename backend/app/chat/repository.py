"""
Lo que el chat necesita guardar, sin decir cómo.

Cualquier clase con estos métodos puede usarse como repositorio: la de
memoria (memory.py) por ahora, una con SQLAlchemy más adelante.
Un repositorio solo guarda y lee datos, las reglas viven en el servicio.
"""

from typing import Protocol

from .domain import Conversation, Member, MemberRole, Message


class ChatRepository(Protocol):
    # conversaciones
    def get_or_create_direct(self, user_id: int,
                             other_id: int) -> Conversation:
        """Devuelve el chat privado de ambos usuarios, nunca se duplica."""
        ...

    def create_group(self, owner_id: int, name: str) -> Conversation:
        """Crea un grupo con su dueño ya dentro."""
        ...

    def get_conversation(self, conversation_id: int) -> Conversation | None:
        ...

    def list_conversations(self, user_id: int) -> list[Conversation]:
        """Todas las conversaciones de las que el usuario es miembro."""
        ...

    # mimrbos
    def add_member(self, conversation_id: int, user_id: int) -> Member:
        """Si el usuario ya es miembro, no cambia nada."""
        ...

    def get_member(self, conversation_id: int,
                   user_id: int) -> Member | None:
        ...

    def list_members(self, conversation_id: int) -> list[Member]:
        """Del miembro más antiguo al más nuevo."""
        ...

    def remove_member(self, conversation_id: int, user_id: int) -> None:
        ...

    def set_role(self, conversation_id: int, user_id: int,
                 role: MemberRole) -> None:
        ...

    def set_last_read(self, conversation_id: int, user_id: int,
                      message_id: int) -> None:
        ...

    # mensajes
    def add_message(self, conversation_id: int, sender_id: int,
                    content: str) -> Message:
        ...

    def list_messages(self, conversation_id: int, limit: int,
                      before_id: int | None = None) -> list[Message]:
        """
        Los últimos mensajes, del más antiguo al más nuevo.
        Con before_id, solo los anteriores a ese mensaje.
        """
        ...
