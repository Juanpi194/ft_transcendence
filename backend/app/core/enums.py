from enum import Enum


class Relationship(str, Enum):
    SELF = "self"
    FRIENDS = "friends"
    REQUEST_SENT = "request_sent"
    REQUEST_RECEIVED = "request_received"
    BLOCKED = "blocked"
    NONE = "none"
