"""
Game rules, independent from the database and from the web layer.

Each game is a pure Python package: it receives a state and a move,
checks that the move is legal and returns the new state. The server
is the only one that decides whether a move is valid; the client only
sends what the player wants to do.

Keeping the rules apart lets them be tested with plain pytest, with
no database or WebSocket involved.
"""
