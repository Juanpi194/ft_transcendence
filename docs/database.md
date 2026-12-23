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

## Mapa de las tablas

Hay dos grupos de tablas, que solo se tocan a través de `users`:

- **Social:** `users`, `friendships` y `blocks`.
- **Partidas:** `matches`, `match_players` y `match_moves`.

```mermaid
erDiagram
    users ||--o{ friendships : "requester_id / addressee_id"
    users ||--o{ blocks : "blocker_id / blocked_id"
    users |o--o{ match_players : "user_id (NULL = IA o cuenta borrada)"
    matches ||--|{ match_players : "match_id"
    matches ||--o{ match_moves : "match_id"

    users {
        int id PK
        string username UK
        string email UK
    }
    friendships {
        int requester_id FK
        int addressee_id FK
        string status
    }
    blocks {
        int blocker_id PK,FK
        int blocked_id PK,FK
    }
    matches {
        int id PK
        string game
        string status
    }
    match_players {
        int match_id PK,FK
        int seat PK
        int user_id FK
        bool is_ai
        int placement
    }
    match_moves {
        int match_id PK,FK
        int ply PK
        string move
    }
```

Cómo leerlo: cada caja es una tabla (solo con sus columnas clave; el detalle está más abajo). `PK` es la clave primaria, `FK` una clave foránea y `UK` un valor único. Las líneas dicen cuántas filas de una tabla corresponden a cada fila de la otra: por ejemplo, una partida (`matches`) tiene uno o más asientos (`match_players`) y cero o más movimientos (`match_moves`).

Una partida de ajedrez guardada se ve así:

- En `matches`, una fila: la partida 7, `chess`, `in_progress`.
- En `match_players`, dos filas: asiento 0 (blancas) para el usuario 3 y asiento 1 (negras) para el usuario 5.
- En `match_moves`, una fila por movimiento: `(7, 1, e2e4)`, `(7, 2, e7e5)`, `(7, 3, g1f3)`...

El tablero **no se guarda**: se reconstruye aplicando los movimientos en orden con `Game.from_moves(...)` (`backend/app/games/chess/game.py`).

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

### `matches`

Guarda **cada partida** de ajedrez o de parchís: a qué juego es, en qué estado está y cuándo empezó y acabó. Junto con `match_players` (quién jugó y en qué puesto quedó) es de donde salen el historial y las estadísticas. Los movimientos están en `match_moves`.

- `id`: clave primaria.
- `game`: `chess` o `parchis` (`match_game_values`). Los textos están en `core/constants.py` (`GAME_CHESS` y `GAME_PARCHIS`).
- `status`: `waiting`, `in_progress`, `finished` o `aborted` (`match_status_values`). Por defecto `waiting`.
- `created_at`: cuándo se creó, con `now()`.
- `started_at` y `finished_at`: vacíos hasta que la partida empieza y termina. Los rellena el código.

### `match_players`

Guarda **los asientos de cada partida**. En ajedrez, el asiento 0 es blancas y el 1 negras. En parchís cada asiento es un color, y una partida tiene de 2 a 4 asientos.

- `match_id`: la partida (clave foránea a `matches.id`).
- `seat`: el asiento, de 0 a 3 (`match_player_seat_range`).
- `user_id`: el jugador (clave foránea a `users.id`). Vale `NULL` si el asiento es de la IA, o si la cuenta se borró.
- `is_ai`: si el asiento lo juega la IA. Falso por defecto.
- `placement`: puesto final, empezando en 1 (ganador). En un empate, los jugadores comparten puesto. Vacío mientras se juega.

Reglas que garantiza la base de datos:

- Un asiento no se puede ocupar dos veces (clave primaria compuesta `match_id` + `seat`).
- Un usuario no puede ocupar dos asientos de la misma partida (`uq_match_players_user`).
- Un asiento de la IA no tiene usuario (`match_player_ai_has_no_user`).
- `placement` es 1 o mayor (`match_player_placement_positive`).
- Si se borra una partida, se borran sus asientos (`ON DELETE CASCADE`).
- Si se borra un usuario, su asiento **se queda** con `user_id = NULL` (`ON DELETE SET NULL`), para no romper el historial de los demás jugadores.

Lo que **no** garantiza el esquema y tendrá que comprobar el código: que el ajedrez tenga exactamente 2 asientos y el parchís de 2 a 4 (`CHESS_PLAYERS`, `PARCHIS_MIN_PLAYERS` y `PARCHIS_MAX_PLAYERS` en `core/constants.py`), y que los asientos sean consecutivos.

### `match_moves`

Guarda **los movimientos de cada partida**, una fila por movimiento. Es la fuente de verdad de la partida: con la lista ordenada por `ply` se reconstruye el tablero. Cada movimiento se guarda **en cuanto se juega**, no al final de la partida, para que una partida en curso sobreviva a un reinicio del servidor y un jugador que recarga la página pueda volver a ella.

- `match_id`: la partida (clave foránea a `matches.id`).
- `ply`: el número de movimiento dentro de la partida, empezando en 1. En ajedrez, los impares son de las blancas y los pares de las negras.
- `move`: el movimiento en notación UCI: casilla de origen y de destino (`e2e4`), más la pieza en una coronación (`e7e8q`). Como mucho 5 letras (`CHESS_MOVE_MAX_LEN` en `core/constants.py`).
- `created_at`: cuándo se jugó, con `now()`.

Reglas que garantiza la base de datos:

- Una partida no puede tener dos movimientos con el mismo número (clave primaria compuesta `match_id` + `ply`). Si llegan dos movimientos a la vez (un doble clic, dos pestañas), solo entra uno y el otro falla.
- `ply` es 1 o mayor (`match_move_ply_positive`).
- Si se borra una partida, se borran sus movimientos (`ON DELETE CASCADE`).

Lo que **no** garantiza el esquema y tendrá que comprobar el código: que el movimiento sea legal, que lo haga el jugador al que le toca y que los `ply` sean consecutivos. De lo primero se encarga `Game.play()` (ver `docs/chess.md`).

El parchís todavía no usa esta tabla: su formato de movimiento, y si hace falta guardar también quién mueve (allí el turno no se deduce de `ply`), está por decidir.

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
7. **Ver el perfil de otro usuario.** Si el usuario no existe, está inactivo o **ha bloqueado a quien lo mira**, la respuesta es la misma (`UserNotFoundError`), para no revelar el bloqueo. Si es quien mira el que ha bloqueado al otro, solo se devuelve lo básico (id, nombre y avatar), sin el número de amigos.
8. **Buscar usuarios.** La búsqueda no distingue mayúsculas, busca el texto dentro del nombre de usuario y devuelve como mucho `SEARCH_RESULTS_LIMIT` resultados. No incluye a quien busca, a los usuarios inactivos ni a quienes han bloqueado a quien busca.
9. **Jugar un movimiento de ajedrez.** Cargar los movimientos de la partida ordenados por `ply`, reconstruirla con `Game.from_moves(...)`, comprobar que el usuario ocupa el asiento al que le toca, validar con `game.play(move)` y solo entonces insertar la fila con `ply = número de movimientos + 1`. Si la partida termina (`game.result()`), en el **mismo commit** se cierra la partida (`status`, `finished_at`) y se rellena el `placement` de cada asiento.

## Servicios

Las reglas anteriores están implementadas en `backend/app/services/`. Los endpoints deben llamar a estas funciones y no escribir en las tablas directamente. Todas reciben la sesión `db` como primer argumento. Las excepciones están en `core/exceptions.py`: las de relaciones entre usuarios heredan de `SocialError`, y las de cuenta y autenticación (por ejemplo `UsernameAlreadyUsedError`) de `AuthError`.

Bloqueos (`blocks.py`):

- `block_user(db, blocker_id, blocked_id)`: crea el bloqueo y borra la amistad o la solicitud pendiente entre ambos. Lanza `SelfBlockError`, `UserNotFoundError` y `AlreadyBlockedError`.
- `unblock_user(db, blocker_id, blocked_id)`: borra el bloqueo. Lanza `NotBlockedError` si no existía.
- `get_blocked_users(db, user_id)`: devuelve la lista de `User` que ha bloqueado `user_id`. Lanza `UserNotFoundError`.

Amigos (`friends.py`):

- `send_friend_request(db, requester_id, addressee_id)`: devuelve la `Friendship` creada (o la aceptada, si la solicitud era cruzada). Lanza `SelfFriendRequestError`, `UserNotFoundError`, `BlockedError`, `FriendRequestAlreadySentError` y `AlreadyFriendsError`.
- `accept_friend_request(db, user_id, requester_id)`: `user_id` es quien recibió la solicitud. Lanza `FriendRequestNotFoundError` y `AlreadyFriendsError`.
- `reject_friend_request(db, user_id, requester_id)`: mismos parámetros y mismas excepciones.
- `cancel_friend_request(db, user_id, addressee_id)`: `user_id` es quien envió la solicitud. Mismas excepciones.
- `remove_friend(db, user_id, friend_id)`: lanza `NotFriendsError`.
- `get_friends(db, user_id)`: devuelve la lista de `User` que son amigos de `user_id`. Lanza `UserNotFoundError`.
- `get_incoming_requests(db, user_id)` y `get_outgoing_requests(db, user_id)`: las solicitudes pendientes recibidas y enviadas. Lanzan `UserNotFoundError`.

Usuarios (`users.py`):

- `search_users(db, requester_id, txt)`: devuelve la lista de `User` cuyo nombre contiene el texto, con las exclusiones de la regla 8.
- `get_user_profile(db, viewer_id, target_id)`: devuelve un `UserProfileData` (el usuario, la relación y el número de amigos) y no un esquema, porque los servicios no importan esquemas: el endpoint construye el `UserProfile`. Lanza `UserNotFoundError`.
- `update_profile(db, user_id, username, avatar_url)`: cambia el nombre y/o el avatar; un valor `None` significa "no tocar". Lanza `UserNotFoundError` y `UsernameAlreadyUsedError`.

La relación entre quien mira y el dueño del perfil es el enum `Relationship` (`core/enums.py`), y el frontend la usa para decidir qué botón enseñar:

- `SELF`: es el propio usuario.
- `FRIENDS`: son amigos.
- `REQUEST_SENT`: quien mira envió una solicitud que sigue pendiente.
- `REQUEST_RECEIVED`: el otro envió una solicitud a quien mira, y sigue pendiente.
- `BLOCKED`: quien mira ha bloqueado al otro.
- `NONE`: no hay relación.

El código HTTP de cada excepción está en `core/error_codes.py` (`http_status_for`). Los endpoints convierten la excepción en la respuesta HTTP con `http_error` (`backend/app/http_errors.py`), que usa esa tabla.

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

- **Partidas:** los servicios para crear partidas, ocupar asientos, guardar movimientos y cerrarlas con su resultado. Las reglas del ajedrez ya están en `backend/app/games/chess/` (`Board` y `Game`), sin base de datos; las del parchís irán en `backend/app/games/parchis/`.
- **Chat:** conversaciones privadas y grupos, mensajes con estado de lectura, edición y borrado. El diseño de las tablas (conversaciones, participantes y mensajes) está pendiente.