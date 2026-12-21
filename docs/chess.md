# Ajedrez

Las reglas del ajedrez están en `backend/app/games/chess/`, en **Python puro**: no saben nada de la base de datos, de los usuarios ni de HTTP. Así se pueden testear solas y las puede usar cualquier parte del backend (el servicio de partidas, el WebSocket, la IA).

Las reglas las escribimos nosotros, sin librerías de ajedrez (ver la nota ² del README).

## Notación

Los movimientos se escriben en **UCI**: casilla de origen y casilla de destino.

- `e2e4`: la pieza de e2 va a e4.
- `e1g1`: el rey hace el enroque corto (la torre se mueve sola).
- `e7e8q`: un peón corona. La quinta letra es la pieza nueva: `q` dama, `r` torre, `b` alfil, `n` caballo.

Las piezas son letras: `K` rey, `Q` dama, `R` torre, `B` alfil, `N` caballo, `P` peón. **Mayúscula = blancas, minúscula = negras.** Una casilla vacía es `.`.

## La idea: la lista de movimientos manda

Una partida **es su lista de movimientos**. El tablero no se guarda: se reconstruye aplicando los movimientos en orden. Por eso en la base de datos solo está la tabla `match_moves` (ver `docs/database.md`), y no una tabla con el tablero.

## `Board` (`board.py`)

El tablero. Sabe qué movimientos permiten las reglas, pero **no juzga**: `apply_move` aplica lo que le digas, sea legal o no. Para eso está `Game`.

- `squares`: lista de 8 filas de 8 letras. La fila 0 es la del 8 (donde empiezan las negras).
- `castling`: derechos de enroque que quedan, como un conjunto de letras (`{"K", "Q", "k", "q"}`).
- `en_passant`: casilla donde se puede capturar al paso ahora mismo, o `None`.
- `piece_at("e2")`: la letra que hay en una casilla.
- `apply_move("e2e4")` / `apply_moves([...])`: mueven piezas, incluido enroque, captura al paso y coronación.
- `moves_from("e2")`: destinos que permite la pieza, **sin mirar si deja al rey en jaque**.
- `legal_moves_from("e2")`: los mismos, quitando los que dejan al propio rey en jaque.
- `is_attacked("e4", by_white)`: si alguna pieza de ese color ataca la casilla.
- `in_check(white)`: si el rey de ese color está en jaque.
- `has_legal_moves(white)`, `is_checkmate(white)`, `is_stalemate(white)`.

## `Game` (`game.py`)

Una partida: la lista de movimientos más el tablero que la interpreta.

- `Game()`: partida nueva.
- `Game.from_moves([...])`: reconstruye una partida. Pasa cada movimiento por `play()`, así que **una lista corrupta lanza error** en vez de dar un tablero imposible.
- `game.moves`: la lista de movimientos.
- `game.board`: el `Board` actual.
- `game.white_to_move`: de quién es el turno (sale de la paridad de la lista).
- `game.play("e2e4")`: comprueba el formato, que la partida no haya acabado, que la pieza sea del bando al que le toca, que el movimiento sea legal y que la coronación lleve letra solo cuando toca. Si algo falla lanza `IllegalMoveError` y **no cambia nada**.
- `game.result()`: `"white"` o `"black"` (ganador por jaque mate), `"draw"` (ahogado) o `None` si la partida sigue.

Ejemplo:

```python
from app.games.chess.game import Game, IllegalMoveError

game = Game.from_moves(["e2e4", "e7e5"])
try:
    game.play("g1f3")
except IllegalMoveError as error:
    print(error)
print(game.white_to_move, game.result())   # False None
```

## Cómo lo usará el servicio de partidas

Ver la regla 7 de `docs/database.md`: cargar los movimientos de `match_moves`, `Game.from_moves(...)`, comprobar que el usuario es quien tiene el turno (asiento 0 = blancas, 1 = negras), `game.play(move)` y, si no lanza error, guardar el movimiento. Si `game.result()` deja de ser `None`, cerrar la partida en el mismo commit.

`Game` no sabe quién es cada jugador: eso está en `match_players`.

## Qué falta

- **Tablas automáticas:** triple repetición, regla de los 50 movimientos y material insuficiente. Ahora mismo solo el ahogado da tablas.
- **Rendirse y tablas por acuerdo:** son acciones de los jugadores, no del tablero. Irán en el servicio.
- **Velocidad:** unas 20.000 posiciones por segundo, sobre todo por el `copy.deepcopy` de `legal_moves_from`. Para una partida entre personas sobra; para la IA habrá que acelerarlo (por ejemplo, con un `undo`). `test_chess_perft.py` sirve para comprobar que la optimización no rompe nada.
- **La IA.**

## Tests

Ver la sección "Tests del ajedrez" de `docs/tests.md`.
