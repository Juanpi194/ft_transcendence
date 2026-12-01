from pydantic import PostgresDsn
from pydantic_settings import BaseSettings

from pydantic import ValidationError


class Settings(BaseSettings):
    database_url: PostgresDsn
    """
    Looks for an environment variable that is named the same way the
    variable is (does not care about uppercase or lowercase).
    When using it, cast it to str.
    """

try:
    settings = Settings()
except ValidationError as e:
    raise RuntimeError("The DATABASE_URL variable is not set "
                       "or is not a valid one.") from e
