from tortoise import fields

from ..enums import Rank, Suit
from .abstract import AbstractModel


class Card(AbstractModel):
    game = fields.ForeignKeyField("models.Game", related_name="cards")
    playership = fields.ForeignKeyField(
        "models.Playership", related_name="cards", null=True
    )
    rank = fields.CharEnumField(enum_type=Rank)
    suit = fields.CharEnumField(enum_type=Suit)

    class Meta:
        unique_together = ("game", "playership", "rank", "suit")
