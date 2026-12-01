import pytest

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.chat.constants import GROUP_MAX_MEMBERS
from app.chat.domain import ConversationType
from app.chat.memory import MemoryChatRepository
from app.chat.router import add_member, block_user, create_group, \
    list_members, list_messages, list_my_blocks, open_direct, \
    remove_member, send_message, unblock_user
from app.chat.schemas import GroupIn, MessageIn, UserIdIn
from tests.helpers import create_block, create_user


# Cada test crea su propio repositorio en memoria, para que lo que guarda
# un test no se mezcle con otro (a diferencia de db, memory.py no se
# reinicia solo entre tests).
@pytest.fixture
def repo() -> MemoryChatRepository:
    return MemoryChatRepository()


def test_open_direct_creates_conversation(db: Session,
                                          repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    conversation = open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                               repo=repo, db=db)
    assert conversation.type == ConversationType.DIRECT, \
        "La conversación debería ser directa."


def test_open_direct_is_not_duplicated(db: Session,
                                       repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    first = open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                        repo=repo, db=db)
    second = open_direct(UserIdIn(user_id=juanpi.id), me=eduardo.id,
                         repo=repo, db=db)
    assert first.id == second.id, \
        "Abrir el mismo chat directo desde cualquiera de los dos lados " \
        "debería devolver la misma conversación."


def test_open_direct_user_not_found(db: Session,
                                    repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    unknown_user_id = -1000
    with pytest.raises(HTTPException) as exc:
        open_direct(UserIdIn(user_id=unknown_user_id), me=juanpi.id,
                   repo=repo, db=db)
    assert exc.value.status_code == 404, \
        "Abrir un chat directo con un usuario que no existe debería " \
        "fallar con 404."


def test_open_direct_blocked_by_other_is_forbidden(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    create_block(db, blocker=juanpi, blocked=eduardo)
    with pytest.raises(HTTPException) as exc:
        open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                   repo=repo, db=db)
    assert exc.value.status_code == 403, \
        "Quien bloquea no debería poder abrir un chat con el usuario " \
        "al que bloqueó."


def test_open_direct_by_blocked_user_is_also_forbidden(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    create_block(db, blocker=juanpi, blocked=eduardo)
    with pytest.raises(HTTPException) as exc:
        open_direct(UserIdIn(user_id=juanpi.id), me=eduardo.id,
                   repo=repo, db=db)
    assert exc.value.status_code == 403, \
        "El bloqueo funciona en ambas direcciones: el usuario bloqueado " \
        "tampoco debería poder abrir el chat."


def test_send_message_in_direct_chat(db: Session,
                                     repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    conversation = open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                               repo=repo, db=db)
    message = send_message(conversation.id, MessageIn(content="hola"),
                           me=juanpi.id, repo=repo, db=db)
    assert message.content == "hola", \
        "El mensaje debería conservar el contenido que se envió."
    assert message.sender_id == juanpi.id, \
        "El mensaje debería estar atribuido a quien lo envió."


def test_send_message_blocked_after_opening_chat_is_forbidden(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    conversation = open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                               repo=repo, db=db)
    create_block(db, blocker=eduardo, blocked=juanpi)
    with pytest.raises(HTTPException) as exc:
        send_message(conversation.id, MessageIn(content="hola"), me=juanpi.id,
                     repo=repo, db=db)
    assert exc.value.status_code == 403, \
        "En cuanto hay un bloqueo entre los dos miembros, enviar un " \
        "mensaje en su chat directo debería estar prohibido."


def test_send_message_in_group_ignores_blocks(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    add_member(group.id, UserIdIn(user_id=eduardo.id), me=juanpi.id,
              repo=repo, db=db)
    create_block(db, blocker=juanpi, blocked=eduardo)

    message = send_message(group.id, MessageIn(content="hola a todos"),
                           me=eduardo.id, repo=repo, db=db)
    assert message.content == "hola a todos", \
        "El bloqueo solo está implementado para chats directos por " \
        "ahora; las reglas de bloqueo en grupos son un diseño " \
        "aparte, todavía pendiente."


def test_add_member_user_not_found(db: Session,
                                    repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    unknown_user_id = -1000
    with pytest.raises(HTTPException) as exc:
        add_member(group.id, UserIdIn(user_id=unknown_user_id), me=juanpi.id,
                  repo=repo, db=db)
    assert exc.value.status_code == 404, \
        "Añadir a un usuario que no existe debería fallar con 404."


def test_list_members_conversation_not_found(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    unknown_conversation_id = -1000
    with pytest.raises(HTTPException) as exc:
        list_members(unknown_conversation_id, me=juanpi.id, repo=repo)
    assert exc.value.status_code == 404, \
        "Leer una conversación que no existe debería fallar con 404."


def test_block_user_creates_real_block(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    block = block_user(eduardo.id, me=juanpi.id, db=db)
    assert block.blocker_id == juanpi.id, \
        "La tabla blocks real debería registrar a juanpi como quien bloquea."
    assert block.blocked_id == eduardo.id, \
        "La tabla blocks real debería registrar a eduardo como el " \
        "usuario bloqueado."


def test_block_user_self_is_rejected(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    with pytest.raises(HTTPException) as exc:
        block_user(juanpi.id, me=juanpi.id, db=db)
    assert exc.value.status_code == 400, \
        "Un usuario no debería poder bloquearse a sí mismo."


def test_block_user_not_found(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    unknown_user_id = -1000
    with pytest.raises(HTTPException) as exc:
        block_user(unknown_user_id, me=juanpi.id, db=db)
    assert exc.value.status_code == 404, \
        "Bloquear a un usuario que no existe debería fallar con 404."


def test_block_user_already_blocked(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    block_user(eduardo.id, me=juanpi.id, db=db)
    with pytest.raises(HTTPException) as exc:
        block_user(eduardo.id, me=juanpi.id, db=db)
    assert exc.value.status_code == 409, \
        "Bloquear al mismo usuario dos veces debería fallar con 409."


def test_list_my_blocks_only_returns_my_own(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    virginia = create_user(db, "virginia")
    create_block(db, blocker=juanpi, blocked=eduardo)
    create_block(db, blocker=virginia, blocked=eduardo)

    blocks = list_my_blocks(me=juanpi.id, db=db)
    assert [b.blocked_id for b in blocks] == [eduardo.id], \
        "Solo deberían listarse los bloqueos hechos por el usuario actual."


def test_unblock_is_not_implemented_yet(db: Session) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    create_block(db, blocker=juanpi, blocked=eduardo)
    with pytest.raises(HTTPException) as exc:
        unblock_user(eduardo.id, me=juanpi.id)
    assert exc.value.status_code == 501, \
        "Todavía no existe un servicio unblock_user en " \
        "services/blocks.py, así que el endpoint debería decirlo " \
        "en vez de escribir directamente en la tabla."


def test_only_owner_can_add_member(db: Session,
                                   repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    virginia = create_user(db, "virginia")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    add_member(group.id, UserIdIn(user_id=eduardo.id), me=juanpi.id,
              repo=repo, db=db)

    with pytest.raises(HTTPException) as exc:
        add_member(group.id, UserIdIn(user_id=virginia.id), me=eduardo.id,
                  repo=repo, db=db)
    assert exc.value.status_code == 403, \
        "Solo quien creó el grupo debería poder añadir miembros nuevos."


def test_non_member_cannot_list_members(db: Session,
                                        repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    with pytest.raises(HTTPException) as exc:
        list_members(group.id, me=eduardo.id, repo=repo)
    assert exc.value.status_code == 403, \
        "Un usuario que no es miembro no debería poder listar los miembros."


def test_non_member_cannot_send_message(db: Session,
                                        repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    with pytest.raises(HTTPException) as exc:
        send_message(group.id, MessageIn(content="hola"), me=eduardo.id,
                     repo=repo, db=db)
    assert exc.value.status_code == 403, \
        "Un usuario que no es miembro no debería poder enviar mensajes " \
        "al grupo."


def test_non_member_cannot_read_messages(db: Session,
                                         repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    with pytest.raises(HTTPException) as exc:
        list_messages(group.id, me=eduardo.id, repo=repo)
    assert exc.value.status_code == 403, \
        "Un usuario que no es miembro no debería poder leer los " \
        "mensajes del grupo."


def test_only_owner_can_remove_other_member(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    virginia = create_user(db, "virginia")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    add_member(group.id, UserIdIn(user_id=eduardo.id), me=juanpi.id,
              repo=repo, db=db)
    add_member(group.id, UserIdIn(user_id=virginia.id), me=juanpi.id,
              repo=repo, db=db)

    with pytest.raises(HTTPException) as exc:
        remove_member(group.id, virginia.id, me=eduardo.id, repo=repo)
    assert exc.value.status_code == 403, \
        "Solo quien creó el grupo debería poder expulsar a otros miembros."


def test_member_can_remove_themselves(db: Session,
                                      repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    group = create_group(GroupIn(name="amigos"), me=juanpi.id, repo=repo)
    add_member(group.id, UserIdIn(user_id=eduardo.id), me=juanpi.id,
              repo=repo, db=db)

    remove_member(group.id, eduardo.id, me=eduardo.id, repo=repo)

    assert repo.get_member(group.id, eduardo.id) is None, \
        "Un miembro debería poder salir del grupo por su cuenta."


def test_cannot_add_member_to_direct_conversation(
        db: Session, repo: MemoryChatRepository) -> None:
    juanpi = create_user(db, "juanpi")
    eduardo = create_user(db, "eduardo")
    virginia = create_user(db, "virginia")
    conversation = open_direct(UserIdIn(user_id=eduardo.id), me=juanpi.id,
                               repo=repo, db=db)

    with pytest.raises(HTTPException) as exc:
        add_member(conversation.id, UserIdIn(user_id=virginia.id),
                  me=juanpi.id, repo=repo, db=db)
    assert exc.value.status_code == 400, \
        "Los chats directos tienen una pareja fija de miembros; no se " \
        "puede añadir a una tercera persona por este endpoint."


def test_group_max_members_is_enforced(db: Session,
                                       repo: MemoryChatRepository) -> None:
    owner = create_user(db, "owner")
    group = create_group(GroupIn(name="grande"), me=owner.id, repo=repo)
    for i in range(GROUP_MAX_MEMBERS - 1):
        member = create_user(db, f"member_{i}")
        add_member(group.id, UserIdIn(user_id=member.id), me=owner.id,
                  repo=repo, db=db)

    one_too_many = create_user(db, "one_too_many")
    with pytest.raises(HTTPException) as exc:
        add_member(group.id, UserIdIn(user_id=one_too_many.id),
                  me=owner.id, repo=repo, db=db)
    assert exc.value.status_code == 409, \
        "Añadir un miembro por encima de GROUP_MAX_MEMBERS debería " \
        "fallar con 409."
