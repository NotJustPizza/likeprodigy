from typing import Type


# Ref: https://github.com/tortoise/tortoise-orm/issues/1071
class InheritParentListener(dict):
    def get(self, cls: Type, default=None):
        listeners = super().get(cls, default)
        if not listeners:
            for parent_cls in cls.__bases__:
                parent_listeners = self.get(parent_cls, default=default)
                if parent_listeners:
                    listeners.update(parent_listeners)
        return listeners
