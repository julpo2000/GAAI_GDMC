from dataclasses import dataclass
from typing import Union, Optional, List, Dict
from copy import copy
from glm import ivec3

from util.util import filledList
from .vectorUtil import Transform, Area
from .interface import Interface
from .block import Block


@dataclass
class Model:
    def __init__(self, size: ivec3 = ivec3(), blocks: Optional[List[List[List[Optional[Block]]]]] = None):
        self.size   = size
        if blocks is not None:
            self.blocks = blocks
        else:
            self.blocks = filledList(size.x, filledList(size.y, filledList(size.z, None)))

    size:   ivec3
    blocks: List[List[List[Optional[Block]]]]

    def block(self, vec: ivec3):
        return self.blocks[vec.x][vec.y][vec.z]

    def build(self, itf: Interface, t = Transform(), substitutions: Optional[Dict[str, str]] = None, replace: Optional[Union[str, List[str]]] = None):
        if not isinstance(t, Transform): t = Transform(t)
        if substitutions is None: substitutions = {}

        itf.transform.push(t)
        for vec in Area(size=self.size).inner:
            block = self.blocks[vec.x][vec.y][vec.z]
            if block is not None:
                blockToPlace = copy(block)
                blockToPlace.name = substitutions.get(block.name, block.name)
                itf.placeBlock(vec, blockToPlace, replace)
        itf.transform.pop(t)
