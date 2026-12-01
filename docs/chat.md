# Chat

## Idea general

Logica del chat en Python. Guarda chats privados, grupos y expulsiones. De momento **no depende de la base de datos ni del login**: todo se guarda en memoria y se borra al parar el programa.

Los bloqueos son la excepción: usan la tabla `blocks` real (la misma que usan `follows`/`friends`), no algo inventado por el chat. La API ya no deja abrir un chat privado ni enviar un mensaje si hay un bloqueo entre los dos usuarios, en cualquier dirección. Todavía falta el desbloqueo (no hay `unblock_user` en `services/blocks.py`) y las reglas de bloqueo dentro de un grupo, que es un diseño aparte.

El chat de prueba por terminal (`chat_server.py`/`chat_terminal.py`) es independiente de todo esto: usa su propio `MemoryChatRepository` con usuarios inventados por nombre, así que ahí el bloqueo sigue sin existir.

Los grupos ya tienen reglas de quién puede qué: solo quien creó el grupo puede añadir o expulsar a otros, pero cualquier miembro puede salirse solo. Para leer miembros, leer mensajes o escribir en una conversación (directa o grupo) hay que ser miembro de ella. Un grupo no puede superar `GROUP_MAX_MEMBERS` (50) integrantes, y los chats directos no admiten añadir o quitar gente (siempre son solo dos).

## Qué hace cada archivo

### `backend/app/chat/`: la logica

Aqui está todo lo del chat. Por ahora, cuando lo probamos en la terminal solo se usan `constants.py`, `domain.py` y `memory.py`.

- `__init__.py` está vacío. Solo sirve para que Python pueda importar la carpeta.
- `constants.py` tiene los límites, como lo largo que puede ser un mensaje.
- `domain.py` explica qué es un chat, un miembro y un mensaje. Los bloqueos ya no están aquí: usan el modelo `Block` real de `app/models/block.py`.
- `repository.py` es la lista de lo que el chat necesita guardar y leer. No hace nada por sí solo.
- `memory.py` es el que guarda las cosas de verdad, en diccionarios. Más adelante se cambiará por la base de datos.
- `schemas.py` comprueba que lo que nos mandan está bien, por ejemplo que el mensaje no esté vacío.
- `dependencies.py` dice quién eres. El id tiene que existir en la tabla `users` de verdad, pero no hace falta contraseña ni token: eso llega con el login de verdad.
- `router.py` tiene las rutas de la API: ver tus chats, abrir uno privado, crear grupos, añadir y expulsar gente, leer y enviar mensajes, y bloquear y desbloquear. Todavía no está conectado a `main.py`, y es mejor no hacerlo hasta que haya login de verdad, porque cualquiera podría hacerse pasar por otro.

### `backend/`: para probarlo

Hay dos archivos que son solo para eso:

- `chat_server.py` recibe los mensajes, los guarda y se los pasa al otro.
- `chat_terminal.py` es cada persona que chatea. Te pregunta quién eres y con quién quieres hablar.

## Cómo probarlo

No hace falta Docker ni instalar nada, solo Linux y Python 3.10 o más nuevo. Abre tres terminales y en todas entra en la carpeta:

```bash
cd backend
```

En la primera arranca el servidor y déjala abierta:

```bash
python3 chat_server.py
```

En las otras dos abre el chat:

```bash
python3 chat_terminal.py
```

En una di que eres `albondiga` y que quieres hablar con `pepe`, y en la otra al revés. Lo que escribas en una aparece en la otra.

También puedes probar a:

- Escribir cuando el otro no está. Al entrar verá el mensaje.
- Salir y volver a entrar. Los mensajes siguen ahí.
- Entrar dos veces con el mismo usuario. No te deja.

Para salir escribe `salir`, y para parar el servidor pulsa `Ctrl+C`.

Si te dice que el servidor no está en marcha, arranca antes `chat_server.py`. Los usuarios tienen que tener al menos 3 letras.

## Cómo ejecutar los tests

```bash
docker compose up -d db
cd backend
set -a; source ../.env; set +a
export DATABASE_URL="postgresql+psycopg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@localhost:5432/transcendence_test"
uv run python -m pytest -v tests/test_chat.py
```

## Qué falta

- Desbloquear (falta `unblock_user` en `services/blocks.py`) y las reglas de bloqueo dentro de un grupo.
- El chat en tiempo real en la web, con WebSockets.
- Guardar conversaciones, miembros y mensajes en la base de datos (los bloqueos ya están ahí).
- El login de verdad.
- ...
