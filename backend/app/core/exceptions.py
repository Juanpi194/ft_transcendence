class SocialError(Exception):
    pass


class SelfFollowError(SocialError):
    pass


class UserNotFoundError(SocialError):
    pass


class BlockedError(SocialError):
    pass


class AlreadyFollowingError(SocialError):
    pass


class NotFollowingError(SocialError):
    pass


class FollowRequestNotFoundError(SocialError):
    pass


class FollowAlreadyAcceptedError(SocialError):
    pass


class AccountAlreadyPublicError(SocialError):
    pass


class AccountAlreadyPrivateError(SocialError):
    pass


class SelfBlockError(SocialError):
    pass


class AlreadyBlockedError(SocialError):
    pass


class NotBlockedError(SocialError):
    pass


class AuthError(Exception):
    pass


class UsernameAlreadyUsedError(AuthError):
    pass


class EmailAlreadyUsedError(AuthError):
    pass


class InvalidCredentialsError(AuthError):
    _ERR_MSG = "Credentials are wrong."

    def __init__(self):
        super().__init__(self._ERR_MSG)


class TokenError(AuthError):
    pass


class ExpiredTokenError(TokenError):
    pass


class InvalidTokenError(TokenError):
    pass
