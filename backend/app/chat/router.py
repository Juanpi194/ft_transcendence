"""
Endpoints HTTP del chat.

El bloqueo usa la tabla blocks real (ver dependencies.py). En los
grupos solo quien los creó puede añadir o expulsar miembros (ver
check_is_owner más abajo); cualquier miembro puede leer, escribir o
salir por su cuenta.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from ..models import Block
from ..services.blocks import block_user as block_user_service
from ..services.exceptions import AlreadyBlockedError, SelfBlockError, \
    UserNotFoundError
from .constants import GROUP_MAX_MEMBERS
from .dependencies import CurrentUserId, DbSession, Repository, \
    check_not_blocked, check_user_exists
from .domain import Conversation, ConversationType, Member, Message
from .repository import ChatRepository
from .schemas import BlockOut, ConversationOut, GroupIn, MemberOut, \
    MessageIn, MessageOut, UserIdIn


router = APIRouter(prefix="/chat", tags=["chat"])


def check_conversation_exists(repo: ChatRepository,
                              conversation_id: int) -> Conversation:
    conversation = repo.get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            "Conversation not found")
    return conversation


def check_is_member(repo: ChatRepository, conversation_id: int,
                    user_id: int) -> None:
    if repo.get_member(conversation_id, user_id) is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            "You are not a member of this conversation")


def check_is_group(conversation: Conversation) -> None:
    if conversation.type != ConversationType.GROUP:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Only groups have members you can add or remove")


def check_is_owner(conversation: Conversation, user_id: int) -> None:
    if conversation.created_by != user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            "Only the group's creator can do this")


# conversaciones
@router.get("/conversations", response_model=list[ConversationOut])
def list_my_conversations(me: CurrentUserId,
                          repo: Repository) -> list[Conversation]:
    return repo.list_conversations(me)


@router.post("/direct", response_model=ConversationOut)
def open_direct(body: UserIdIn, me: CurrentUserId,
                repo: Repository, db: DbSession) -> Conversation:
    check_user_exists(db, body.user_id)
    check_not_blocked(db, me, body.user_id)
    return repo.get_or_create_direct(me, body.user_id)


@router.post("/groups", response_model=ConversationOut,
             status_code=status.HTTP_201_CREATED)
def create_group(body: GroupIn, me: CurrentUserId,
                 repo: Repository) -> Conversation:
    return repo.create_group(me, body.name)


# miembros
@router.get("/conversations/{conversation_id}/members",
            response_model=list[MemberOut])
def list_members(conversation_id: int, me: CurrentUserId,
                 repo: Repository) -> list[Member]:
    check_conversation_exists(repo, conversation_id)
    check_is_member(repo, conversation_id, me)
    return repo.list_members(conversation_id)


@router.post("/conversations/{conversation_id}/members",
             response_model=MemberOut)
def add_member(conversation_id: int, body: UserIdIn, me: CurrentUserId,
               repo: Repository, db: DbSession) -> Member:
    conversation = check_conversation_exists(repo, conversation_id)
    check_is_group(conversation)
    check_is_owner(conversation, me)
    check_user_exists(db, body.user_id)
    if len(repo.list_members(conversation_id)) >= GROUP_MAX_MEMBERS:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            "The group already has the maximum number "
                            "of members")
    return repo.add_member(conversation_id, body.user_id)


@router.delete("/conversations/{conversation_id}/members/{user_id}",
               status_code=status.HTTP_204_NO_CONTENT)
def remove_member(conversation_id: int, user_id: int, me: CurrentUserId,
                  repo: Repository) -> None:
    conversation = check_conversation_exists(repo, conversation_id)
    check_is_group(conversation)
    if user_id != me:
        check_is_owner(conversation, me)
    repo.remove_member(conversation_id, user_id)


# mensajes
@router.get("/conversations/{conversation_id}/messages",
            response_model=list[MessageOut])
def list_messages(conversation_id: int, me: CurrentUserId, repo: Repository,
                  limit: Annotated[int, Query(ge=1, le=100)] = 50,
                  before_id: int | None = None) -> list[Message]:
    check_conversation_exists(repo, conversation_id)
    check_is_member(repo, conversation_id, me)
    return repo.list_messages(conversation_id, limit, before_id)


@router.post("/conversations/{conversation_id}/messages",
             response_model=MessageOut,
             status_code=status.HTTP_201_CREATED)
def send_message(conversation_id: int, body: MessageIn, me: CurrentUserId,
                 repo: Repository, db: DbSession) -> Message:
    conversation = check_conversation_exists(repo, conversation_id)
    check_is_member(repo, conversation_id, me)
    if conversation.type == ConversationType.DIRECT:
        other = next((m.user_id for m in repo.list_members(conversation_id)
                     if m.user_id != me), None)
        if other is not None:
            check_not_blocked(db, me, other)
    return repo.add_message(conversation_id, me, body.content)


# bloqueos (tabla blocks real, compartida con el resto de la app)
@router.get("/blocks", response_model=list[BlockOut])
def list_my_blocks(me: CurrentUserId, db: DbSession) -> list[Block]:
    stmt = select(Block).where(Block.blocker_id == me)
    return list(db.scalars(stmt))


@router.put("/blocks/{user_id}", response_model=BlockOut)
def block_user(user_id: int, me: CurrentUserId, db: DbSession) -> Block:
    try:
        return block_user_service(db, me, user_id)
    except SelfBlockError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e
    except UserNotFoundError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except AlreadyBlockedError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e


@router.delete("/blocks/{user_id}")
def unblock_user(user_id: int, me: CurrentUserId) -> None:
    """
    TODO: todavía no existe un `unblock_user` en services/blocks.py.
    Cuando exista, llamarlo aquí en vez de devolver 501.
    """
    raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED,
                        "Unblock not implemented yet")
