from datetime import datetime, timedelta
from uuid import UUID
from typing import List, Dict

from tortoise.functions import Count
from tortoise.queryset import QuerySetSingle

from .db.models import User
from .exceptions import PermissionException

from jose import jwt

from .exceptions import AuthException


def _annotate_user_query(
    user_query: QuerySetSingle[User],
    model_perm_subqueries: List[Count],
    field_perm_subqueries: Dict[str, Count] | None = None,
) -> QuerySetSingle[User]:
    user_query = user_query.only("is_admin")
    for index, subquery in enumerate(model_perm_subqueries):
        user_query = user_query.annotate(**{f"has_perm_{index}": subquery})

    if field_perm_subqueries is not None:
        for field, subquery in field_perm_subqueries.items():
            user_query = user_query.annotate(**{f"has_perm_to_{field}": subquery})
    return user_query


async def check_user_perms(
    user_query: QuerySetSingle[User],
    model_perm_subqueries: List[Count],
    field_perm_subqueries: Dict[str, Count] | None = None,
) -> None:
    """User must have ONE of model permissions and ALL field permissions (if defined) or be admin"""
    user = await _annotate_user_query(
        user_query, model_perm_subqueries, field_perm_subqueries
    )
    if user.is_admin:
        return
    for index in range(len(model_perm_subqueries)):
        if getattr(user, f"has_perm_{index}"):
            if field_perm_subqueries is None:
                return
            else:
                for field, field_perm_subquery in field_perm_subqueries.items():
                    if not getattr(user, f"has_perm_to_{field}"):
                        raise PermissionException(
                            f"Missing field permissions to: {field}."
                        )
                return
    raise PermissionException()


class Token:
    data: dict
    encoded_data: str
    __algorithm: str = "HS256"

    def __init__(self, data: dict, encoded_data: str):
        if "sub" not in data or "exp" not in data:
            raise AuthException("Invalid token")
        self.data = data
        self.encoded_data = encoded_data

    def __str__(self):
        return self.encoded_data

    @property
    def exp(self) -> int:
        return self.data["exp"]

    @property
    def sub(self) -> UUID:
        return UUID(self.data["sub"])

    @property
    def scopes(self) -> List[str]:
        if "scopes" in self.data:
            return self.data["scopes"]
        else:
            return []

    @classmethod
    def create(cls, secret: str, sub: str | UUID, scopes: List[str] | None = None):
        expire = datetime.utcnow() + timedelta(minutes=30)
        data = {"sub": str(sub), "exp": expire}
        if scopes:
            data["scopes"] = scopes
        encoded_data = jwt.encode(data, secret, algorithm=cls.__algorithm)
        return cls(data, encoded_data)

    @classmethod
    def load(cls, secret: str, encoded_data: str):
        encoded_data = encoded_data
        data = jwt.decode(encoded_data, secret, algorithms=[cls.__algorithm])
        token = cls(data, encoded_data)
        token.verify()
        return token

    def verify(self) -> None:
        if not datetime.utcnow() < datetime.fromtimestamp(self.exp):
            raise AuthException("Expired token")
