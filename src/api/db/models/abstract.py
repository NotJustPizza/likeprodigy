from typing import Dict

from tortoise import fields, Model
from tortoise.signals import Signals
from ..listeners import InheritParentListener


class AbstractModel(Model):
    _listeners: Dict[Signals, InheritParentListener] = {
        Signals.pre_save: InheritParentListener(),
        Signals.pre_delete: InheritParentListener(),
        Signals.post_save: InheritParentListener(),
        Signals.post_delete: InheritParentListener()
    }

    uuid = fields.UUIDField(pk=True)

    class Meta:
        abstract = True
