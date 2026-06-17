from dataclasses import dataclass

from .config import RESOURCE_COLORS


@dataclass
class Resource:
    name: str
    amount: int

    @property
    def color(self):
        return RESOURCE_COLORS[self.name]
