class SocialError(Exception):
    pass


class UserNotFoundError(SocialError):
    pass


class BlockedError(SocialError):
    pass


class SelfFriendRequestError(SocialError):
    pass


class FriendRequestAlreadySentError(SocialError):
    pass


class FriendRequestNotFoundError(SocialError):
    pass


class AlreadyFriendsError(SocialError):
    pass


class NotFriendsError(SocialError):
    pass


class SelfBlockError(SocialError):
    pass


class AlreadyBlockedError(SocialError):
    pass


class NotBlockedError(SocialError):
    pass


class MatchError(Exception):
    pass


class MatchNotFoundError(MatchError):
    pass


class MatchNotJoinableError(MatchError):
    """The match is not waiting for players, or it is of another game."""
    pass


class AlreadyInMatchError(MatchError):
    pass


class NotInMatchError(MatchError):
    pass


class MatchNotInProgressError(MatchError):
    pass


class NotYourTurnError(MatchError):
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
