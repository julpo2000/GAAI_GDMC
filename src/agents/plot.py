from dataclasses import dataclass
from glm import ivec2
from mc.vectorUtil import Rect
from typing import List


@dataclass
class Plot:
    rect: Rect
    door: ivec2
    road_id: int


@dataclass
class Road:
    id: int
    nodes: List[ivec2]
    pixels: List[ivec2]
    width: int

