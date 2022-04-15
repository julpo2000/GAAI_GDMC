from dataclasses import dataclass
from typing import List, Dict
from copy import copy

from block import Block
from vectorInterface import VectorInterface as VInterface

from vectors import Vec3, vec3, Transform
from util import filled_list



@dataclass
class Model:
    def __init__(self, size: Vec3 = vec3(0, 0, 0), blocks = None):
        self.size   = size
        if blocks is not None:
            self.blocks = blocks
        else:
            self.blocks = filled_list(size[0], filled_list(size[1], filled_list(size[2], None)))

    size:   Vec3
    blocks: List[List[List[Block]]]

    def block(self, vec: Vec3):
        return self.blocks[vec[0]][vec[1]][vec[2]]

    def buildAt(self, t: Transform, substitutions: Dict[str, str] = None, replace=None, vitf: VInterface = VInterface()):
        if not isinstance(t, Transform): t = Transform(t)
        if substitutions is None: substitutions = {}

        vitf.transform.push(t)
        for x in range(self.size[0]):
            for y in range(self.size[1]):
                for z in range(self.size[2]):
                    block = self.blocks[x][y][z]
                    if block is not None:
                        blockToPlace = copy(block)
                        blockToPlace.name = substitutions.get(block.name, block.name)
                        vitf.placeBlock(Transform(vec3(x, y, z)), blockToPlace, replace)
        vitf.transform.pop(t)
