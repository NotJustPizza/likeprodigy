from typing import Type, TypeAlias

from tortoise import Tortoise
from tortoise.contrib.pydantic import pydantic_model_creator
from tortoise.models import Model

from .db.models import Card, Game, Playership, User


def create_pydantic(cls: Type[Model], exclude: tuple = ()) -> TypeAlias:
    return pydantic_model_creator(
        cls,
        name=f"{cls.__name__}Create",
        exclude=("uuid", "created_at", "modified_at") + exclude,
    )


def update_pydantic(
    cls: Type[Model], exclude: tuple = (), optional: tuple = ()
) -> TypeAlias:
    return pydantic_model_creator(
        cls,
        name=f"{cls.__name__}Update",
        exclude=("uuid", "created_at", "modified_at") + exclude,
        optional=optional,
    )


def out_pydantic(cls: Type[Model], exclude: tuple = ()) -> TypeAlias:
    return pydantic_model_creator(cls, name=f"{cls.__name__}Out", exclude=exclude)


# Ref: https://tortoise.github.io/examples/pydantic.html#early-model-init
Tortoise.init_models(["src.api.db.models"], "models")

CardCreatePydantic = create_pydantic(Card)
CardUpdatePydantic = update_pydantic(Card, exclude=("game", "rank", "suit"))
CardOutPydantic = out_pydantic(Card)

GameCreatePydantic = create_pydantic(Game)
GameUpdatePydantic = update_pydantic(Game)
GameOutPydantic = out_pydantic(Game)

PlayershipCreatePydantic = create_pydantic(Playership, exclude=("is_active", "cards"))
PlayershipUpdatePydantic = update_pydantic(
    Playership, exclude=("cards", "game_id", "user_id")
)
PlayershipOutPydantic = out_pydantic(Playership)

UserCreatePydantic = create_pydantic(User, exclude=("games",))
UserUpdatePydantic = update_pydantic(
    User,
    exclude=("games",),
    optional=("email", "password", "is_active", "is_admin"),
)
UserOutPydantic = out_pydantic(User, exclude=("password",))
