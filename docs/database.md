# Base de datos

## Visión general

- La base de datos es **PostgreSQL**, y se accede desde el backend con **SQLAlchemy**.
- Los modelos (las clases que representan las tablas) están en `backend/app/models/`, un archivo por modelo, y se exportan en `models/__init__.py`.
- El esquema solo se cambia mediante **migraciones de Alembic**, nunca a mano.
- Para mirar la base desde la terminal (con los contenedores arrancados):

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Dentro de `psql`, `\dt` lista las tablas y `\d nombre_tabla` describe una. Más detalles de Docker en `docs/docker.md`.

## Tablas

### `users`

Guarda las cuentas de usuario.

- `id`: clave primaria.
- `username` y `email`: únicos y obligatorios.
- `hashed_password`: la contraseña ya cifrada. Nunca se guarda en claro.
- `avatar_url`: opcional. El valor por defecto (`DEFAULT_AVATAR`) lo pone el código Python.
- `is_active`: booleano, obligatorio, verdadero por defecto.
- `created_at`: fecha de creación, que rellena la base con `now()`.

### `friendships`

Guarda las **amistades y las solicitudes de amistad**. Una fila significa "A ha pedido ser amigo de B" (`pending`) o "A y B son amigos" (`accepted`). Hay **una sola fila por pareja**, da igual quién la empezara.

Refleja el **estado actual**, no un historial: rechazar o cancelar una solicitud, o dejar de ser amigos, **borra la fila**.

- `requester_id`: quién envió la solicitud (clave foránea a `users.id`).
- `addressee_id`: a quién se la envió (clave foránea a `users.id`).
- `status`: `accepted` o `pending`. **No tiene valor por defecto a propósito**: quien escribe el código está obligado a decidirlo. Los textos están en `core/constants.py` (`FRIENDSHIP_ACCEPTED_TXT` y `FRIENDSHIP_PENDING_TXT`).
- `created_at`: cuándo se creó, con `now()`.

Reglas que garantiza la propia base de datos:

- Una pareja de usuarios solo puede tener una fila, **en cualquiera de las dos direcciones** (índice único `uq_friendships_pair` sobre `least(requester_id, addressee_id)` y `greatest(...)`). Si A ya pidió a B, no puede existir también la fila B → A.
- Nadie puede ser amigo de sí mismo (`disallow_self_friendship`).
- `status` solo admite los valores permitidos (`friendship_status_values`).
- Los dos usuarios tienen que existir (claves foráneas).
- Si se borra un usuario, se borran sus filas de `friendships` (`ON DELETE CASCADE`).
- Hay un índice sobre `addressee_id`, para consultar rápido las solicitudes que ha recibido alguien.

### `blocks`

Guarda **quién bloquea a quién**. Una fila significa "A bloquea a B", en una sola dirección. Desbloquear es **borrar la fila**.

- `blocker_id`: quién bloquea (clave foránea a `users.id`).
- `blocked_id`: a quién se bloquea (clave foránea a `users.id`).
- `created_at`: cuándo se bloqueó, con `now()`.

Reglas que garantiza la base de datos:

- No se puede bloquear dos veces al mismo usuario (clave primaria compuesta).
- Nadie puede bloquearse a sí mismo (`disallow_autoblock`).
- Si se borra un usuario, se borran sus bloqueos (`ON DELETE CASCADE`).
- Hay un índice sobre `blocked_id`.

Esta tabla la usará también el chat.

## Convenciones comunes

- Las columnas que apuntan a otra tabla acaban en `_id`.
- `created_at` lo rellena la base de datos (`server_default`), no el código.
- Los valores por defecto que importan para la integridad de los datos están **en la base de datos** (`server_default`), no solo en Python, para que se cumplan aunque el `INSERT` no venga del backend.
- Las tablas que conectan dos usuarios usan una clave primaria compuesta, sin columna `id` propia.

## Reglas que debe cumplir el código

Estas reglas **no las impone el esquema**: tiene que cumplirlas el código del backend (los endpoints y las funciones que llaman). La base de datos solo guarda los datos y rechaza los inválidos, pero no ejecuta acciones por su cuenta.

1. **Enviar una solicitud.** Crea la fila con `status = pending`. Antes hay que comprobar que no existe un bloqueo entre los dos usuarios, en cualquiera de las dos direcciones.
2. **Solicitudes cruzadas.** Si B ya había pedido a A y ahora A pide a B, no se crea otra fila: se acepta la de B.
3. **Responder.** Solo quien **recibió** la solicitud puede aceptarla o rechazarla, y solo quien la **envió** puede cancelarla. Rechazar y cancelar borran la fila. Sobre una amistad ya aceptada no se puede hacer ninguna de las tres cosas (`AlreadyFriendsError`): para eso está eliminar al amigo.
4. **Eliminar a un amigo.** Lo puede hacer cualquiera de los dos y borra la fila.
5. **Bloquear.** Al bloquear a alguien se borra la fila entre ambos (amistad o solicitud pendiente), y todo debe hacerse en **una sola transacción**.
6. **Amigos.** Solo cuentan las filas con `status = accepted`, en las dos direcciones. Una solicitud pendiente no es una amistad.

## Servicios

Las reglas anteriores están implementadas en `backend/app/services/`. Los endpoints deben llamar a estas funciones y no escribir en las tablas directamente. Todas reciben la sesión `db` como primer argumento y todas las excepciones heredan de `SocialError` (`core/exceptions.py`).

Bloqueos (`blocks.py`):

- `block_user(db, blocker_id, blocked_id)`: crea el bloqueo y borra la amistad o la solicitud pendiente entre ambos. Lanza `SelfBlockError`, `UserNotFoundError` y `AlreadyBlockedError`.
- Desbloquear todavía no tiene servicio.

Amigos (`friends.py`):

- `send_friend_request(db, requester_id, addressee_id)`: devuelve la `Friendship` creada (o la aceptada, si la solicitud era cruzada). Lanza `SelfFriendRequestError`, `UserNotFoundError`, `BlockedError`, `FriendRequestAlreadySentError` y `AlreadyFriendsError`.
- `accept_friend_request(db, user_id, requester_id)`: `user_id` es quien recibió la solicitud. Lanza `FriendRequestNotFoundError` y `AlreadyFriendsError`.
- `reject_friend_request(db, user_id, requester_id)`: mismos parámetros y mismas excepciones.
- `cancel_friend_request(db, user_id, addressee_id)`: `user_id` es quien envió la solicitud. Mismas excepciones.
- `remove_friend(db, user_id, friend_id)`: lanza `NotFriendsError`.
- `get_friends(db, user_id)`: devuelve la lista de `User` que son amigos de `user_id`. Lanza `UserNotFoundError`.
- `get_incoming_requests(db, user_id)` y `get_outgoing_requests(db, user_id)`: las solicitudes pendientes recibidas y enviadas. Lanzan `UserNotFoundError`.

El código HTTP de cada excepción está en `core/error_codes.py` (`http_status_for`).

Dos cosas que hay que tener en cuenta al usarlos:

- Los servicios que modifican datos hacen su propio commit. Los que solo consultan (las listas) no modifican nada.
- **Los servicios no comprueban quién llama.** Solo reciben ids. El endpoint saca el id del usuario del token (con la dependencia `get_current_user`), y nunca de un parámetro que envíe el cliente. Los endpoints están en `backend/app/routers/`, y la lista actualizada está en `/docs`.

## Cómo cambiar el esquema

1. Modificar el modelo en `backend/app/models/`.
2. Generar la migración:

```bash
docker compose exec backend alembic revision --autogenerate -m "mensaje en imperativo"
```

3. **Leer el archivo generado** antes de aplicarlo. Alembic no detecta todo, y hay que comprobar que contiene lo que se espera (restricciones, índices, `server_default`...).
4. Aplicarla y comprobar el resultado:

```bash
docker compose exec backend alembic upgrade head
```

Normas:

- **No editar migraciones que ya estén integradas en `main`.** Los cambios se hacen con una migración nueva.
- **Los cambios del esquema pasan por quien lleva la base de datos.** Si dos personas generan una migración a la vez a partir del mismo punto, la cadena se bifurca (dos "cabezas") y hay que arreglarlo a mano.

## Pendiente y futuro

- **Chat:** conversaciones privadas y grupos, mensajes con estado de lectura, edición y borrado. El diseño de las tablas (conversaciones, participantes y mensajes) está pendiente.