from pydantic import PostgresDsn
from pydantic_settings import BaseSettings

from pydantic import ValidationError


class Settings(BaseSettings):
    database_url: PostgresDsn
    token_secret_key: str
    token_algorithm: str
    token_expire_minutes: int
    """
    Looks for an environment variable that is named the same way the
    variable is (does not care about uppercase or lowercase).
    When using it, cast it to str.
    """

try:
    settings = Settings()
except ValidationError as e:
    raise RuntimeError("Missing or invalid environment variables; "
                       "see .env.example") from e
