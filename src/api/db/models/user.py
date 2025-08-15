from typing import List, Optional, Type

from argon2 import PasswordHasher
from tortoise import BaseDBAsyncClient, fields
from tortoise.signals import pre_save

from .abstract import AbstractModel
from .game import Game
from .mixins import TimestampMixin
from .playership import Playership
from ..validators import EmailValidator


class User(TimestampMixin, AbstractModel):
    email = fields.CharField(
        255,
        unique=True,
        validators=[EmailValidator()],
    )
    password = fields.CharField(97, null=True)
    is_active = fields.BooleanField(null=False, default=True)
    is_admin = fields.BooleanField(null=False, default=False)

    games: fields.ReverseRelation[Game]
    playerships: fields.ReverseRelation[Playership]

    class PydanticMeta:
        exclude = ("playerships",)


@pre_save(User)
async def user_pre_save(
    sender: Type[User],
    instance: User,
    using_db: Optional[BaseDBAsyncClient],
    update_fields: List[str],
) -> None:
    if (not update_fields or "password" in update_fields) and instance.password:
        hasher = PasswordHasher()
        instance.password = hasher.hash(instance.password)
