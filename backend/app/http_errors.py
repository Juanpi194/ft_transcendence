from fastapi import HTTPException

from .core.exceptions import SocialError, AuthError
from .core.error_codes import http_status_for


def http_error(e: SocialError | AuthError) -> HTTPException:
    return HTTPException(status_code=http_status_for(e), detail=str(e))
