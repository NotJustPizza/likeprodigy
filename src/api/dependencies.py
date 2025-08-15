from functools import lru_cache

from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from tortoise.queryset import QuerySetSingle

from .db.models.user import User
from .settings import Settings
from .exceptions import AuthException
from .auth import Token

_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


@lru_cache()
def get_settings():
    return Settings()


class Auth:
    scope: str | None
    token: Token

    def __init__(self, scope: str | None = None):
        self.scope = scope

    def __call__(
        self,
        settings: Settings = Depends(get_settings),
        encoded_token: str = Depends(_oauth2_scheme),
    ):
        self.token = Token.load(settings.app_key, encoded_token)
        if (
            "global" not in self.token.scopes
            and self.scope
            and self.scope not in self.token.scopes
        ):
            raise AuthException(f"Missing required scope: {self.scope}")
        return self

    @property
    def user_query(self) -> QuerySetSingle[User]:
        return User.get(pk=self.token.sub)

    @property
    def user_uuid(self) -> UUID:
        return self.token.sub
