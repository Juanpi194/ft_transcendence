from .exceptions import AlreadyBlockedError, AlreadyFriendsError, \
    BlockedError, EmailAlreadyUsedError, ExpiredTokenError, \
    FriendRequestAlreadySentError, FriendRequestNotFoundError, \
    InvalidCredentialsError, InvalidTokenError, NotBlockedError, NotFriendsError, \
    SelfBlockError, SelfFriendRequestError, UsernameAlreadyUsedError, \
    UserNotFoundError

DEFAULT_ERR_CODE = 400

ERR_CODES: dict[type[Exception], int] = {
    SelfFriendRequestError: 400,
    SelfBlockError: 400,
    ExpiredTokenError: 401,
    InvalidCredentialsError: 401,
    InvalidTokenError: 401,
    BlockedError: 403,
    FriendRequestNotFoundError: 404,
    NotBlockedError: 404,
    NotFriendsError: 404,
    UserNotFoundError: 404,
    AlreadyBlockedError: 409,
    AlreadyFriendsError: 409,
    EmailAlreadyUsedError: 409,
    FriendRequestAlreadySentError: 409,
    UsernameAlreadyUsedError: 409
}


def http_status_for(error: Exception) -> int:
    return ERR_CODES.get(type(error), DEFAULT_ERR_CODE)
