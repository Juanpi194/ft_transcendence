from enum import Enum


class Relationship(str, Enum):
    SELF = "self"
    FOLLOWING = "following"
    PENDING = "pending"
    BLOCKED = "blocked"
    NONE = "none"
