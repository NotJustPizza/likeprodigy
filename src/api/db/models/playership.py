from tortoise import fields

from .abstract import AbstractModel
from .card import Card


class Playership(AbstractModel):
    is_active = fields.BooleanField(null=False, default=False)
    is_host = fields.BooleanField(null=False, default=False)
    game = fields.ForeignKeyField("models.Game", related_name="playerships")
    user = fields.ForeignKeyField("models.User", related_name="playerships")

    cards: fields.ReverseRelation[Card]

    class PermissionsMeta:
        test = []

    class PydanticMeta:
        exclude = ("game", "user")
