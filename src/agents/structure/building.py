from dataclasses import dataclass
from enum import Enum, auto

from agents.plot import Plot


@dataclass
class Building:
    class Type(Enum):
        Commerce      = auto()
        Entertainment = auto()
        Farm          = auto()
        Industry      = auto()
        Residential   = auto()

    plot: Plot
    type: Type
