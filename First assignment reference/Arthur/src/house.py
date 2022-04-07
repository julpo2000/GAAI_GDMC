from typing import List
from dataclasses import dataclass

from vectors import Vec3, Area
from util import filled_list


@dataclass
class Tile:
    inside: bool = False
    staircase0: bool = False
    staircase1: bool = False
    bed: bool = False
    furnitureBlocked: bool = False


@dataclass
class House:
    def __init__(self, size: Vec3):
        self.size          = size
        self.tiles         = filled_list(size[1], filled_list(size[0], filled_list(size[2], Tile())))

    size:      Vec3
    tiles:     List[List[List[Tile]]] # Indexed as y, x, z
    mainShape: Area
    sideShape: Area
    door:      Vec3

    def tile(self, vec: Vec3):
        return self.tiles[vec[1]][vec[0]][vec[2]]
