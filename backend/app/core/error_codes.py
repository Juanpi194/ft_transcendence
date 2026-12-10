from .exceptions import AccountAlreadyPrivateError, AccountAlreadyPublicError, \
    AlreadyBlockedError, AlreadyFollowingError, AuthError, \
    BlockedError, EmailAlreadyUsedError, ExpiredTokenError, \
    FollowAlreadyAcceptedError, FollowRequestNotFoundError, \
    InvalidCredentialsError, InvalidTokenError, NotFollowingError, NotBlockedError, \
    SelfBlockError, SelfFollowError, SocialError, TokenError, UsernameAlreadyUsedError, \
    UserNotFoundError

ERR_CODES: dict[type[Exception], int] = {
    SelfFollowError: 400,
    SelfBlockError: 400,
    ExpiredTokenError: 401,
    InvalidCredentialsError: 401,
    InvalidTokenError: 401,
    BlockedError: 403,
    FollowRequestNotFoundError: 404,
    NotFollowingError: 404,
    NotBlockedError: 404,
    UserNotFoundError: 404,
    AccountAlreadyPublicError: 409,
    AccountAlreadyPrivateError: 409,
    AlreadyBlockedError: 409,
    AlreadyFollowingError: 409,
    EmailAlreadyUsedError: 409,
    FollowAlreadyAcceptedError: 409,
    UsernameAlreadyUsedError: 409
}
