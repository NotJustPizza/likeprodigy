from tortoise import fields

from .abstract import AbstractModel
from .card import Card
from .mixins import TimestampMixin, NameMixin
from .playership import Playership


class Game(NameMixin, TimestampMixin, AbstractModel):
    is_active = fields.BooleanField(null=False, default=True)
    users = fields.ManyToManyField(
        "models.User", related_name="games", through="playership"
    )

    playerships: fields.ReverseRelation[Playership]
    cards: fields.ReverseRelation[Card]

    class PydanticMeta:
        exclude = ("users", "playerships", "cards")
