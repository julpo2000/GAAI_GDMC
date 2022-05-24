"""
Wrappers around gdpc v5.0 that work with vectors
"""

from typing import Optional, Union, List
from glm import ivec3
from gdpc import geometry

from .vectorUtil import FORWARD, LEFT, Rect, Area, addY, areaBetween, Transform
from .block import Block
from .interface import Interface


def placeLine(itf: Interface, first: ivec3, last: ivec3, block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    globalFirst = itf.transform * first
    globalLast  = itf.transform * last
    globalRotation = (rotation + itf.transform.rotation) % 4 # We cannot interpolate rotations, so we take only one
    geometry.placeLine(
        globalFirst.x, globalFirst.y, globalFirst.z,
        globalLast .x, globalLast .y, globalLast .z,
        block.toString(globalRotation),
        replace,
        interface = itf.gdpcInterface
    )


def placeCuboid(itf: Interface, first: ivec3, last: ivec3, block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None, hollow: bool = False):
    globalFirst = itf.transform * first
    globalLast  = itf.transform * last
    globalRotation = (rotation + itf.transform.rotation) % 4 # We cannot interpolate rotations, so we take only one
    geometry.placeCuboid(
        globalFirst[0], globalFirst[1], globalFirst[2],
        globalLast [0], globalLast [1], globalLast [2],
        block.toString(globalRotation),
        replace, hollow,
        interface = itf.gdpcInterface
    )


def placeArea(itf: Interface, area: Area, block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None, hollow: bool = False):
    placeCuboid(itf, area.begin, area.end - 1, block, rotation, replace, hollow)


def placeCornerPillars(itf, area, block):
    pillar = Area(area.begin, ivec3(1,area.size.y,1))
    placeArea(itf, pillar, block)
    pillar.begin += LEFT * (area.size.x-1)
    placeArea(itf, pillar, block)
    pillar.begin += FORWARD * (area.size.z-1)
    placeArea(itf, pillar, block)
    pillar.begin -= LEFT * (area.size.x-1)
    placeArea(itf, pillar, block)


def placeRect(itf: Interface, rect: Rect, y: int, block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None, hollow: bool = False):
    placeArea(itf, rect.toArea(y, 1), block, rotation, replace, hollow)


def placeList(itf: Interface, block_list: List[ivec3], block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    for block_pos in block_list:
        itf.placeBlock(Transform(block_pos, rotation), block, replace)


def placeRectOutline(itf: Interface, rect: Rect, y: int, block: Block, rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    transform = Transform(addY(rect.offset, y))
    itf.transform.push(transform)
    placeLine(itf, first=ivec3(0, 0, 0), last=ivec3(rect.size.x - 1, 0, 0),
              block=block, rotation=rotation, replace=replace)
    placeLine(itf, first=ivec3(rect.size.x - 1, 0, 0), last=ivec3(rect.size.x - 1, 0, rect.size.y - 1),
              block=block, rotation=rotation, replace=replace)
    placeLine(itf, first=ivec3(rect.size.x - 1, 0, rect.size.y - 1), last=ivec3(0, 0, rect.size.y - 1),
              block=block, rotation=rotation, replace=replace)
    placeLine(itf, first=ivec3(0, 0, rect.size.y - 1), last=ivec3(0, 0, 0),
              block=block, rotation=rotation, replace=replace)
    itf.transform.pop(transform)


def placeCheckeredCuboid(itf: Interface, first: ivec3, last: ivec3, block1: Block, block2: Block = Block("minecraft:air"), rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    placeCheckeredArea(itf, areaBetween(first, last), block1, block2, rotation, replace)


def placeCheckeredArea(itf: Interface, area: Area, block1: Block, block2: Block = Block("minecraft:air"), rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    i = 0
    for x in range(area.begin.x, area.end.x):
        i = (i + 1) % 2
        j = i
        for y in range(area.begin.y, area.end.y):
            j = (j + 1) % 2
            k = j
            for z in range(area.begin.z, area.end.z):
                k = (k + 1) % 2
                itf.placeBlock(Transform(ivec3(x,y,z), rotation), block1 if k == 0 else block2, replace)


def placeZStripedArea(itf: Interface, area: Area, block1: Block, block2: Block = Block("minecraft:air"), rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    i = 0
    for x in range(area.begin.x, area.end.x):
        i = (i + 1) % 2
        j = i
        for y in range(area.begin.y, area.end.y):
            # j = (j + 1) % 2
            k = j
            for z in range(area.begin.z, area.end.z):
                # k = (k + 1) % 2
                itf.placeBlock(Transform(ivec3(x,y,z), rotation), block1 if k == 0 else block2, replace)


def placeXStripedArea(itf: Interface, area: Area, block1: Block, block2: Block = Block("minecraft:air"), rotation: int = 0, replace: Optional[Union[str, List[str]]] = None):
    i = 0
    for x in range(area.begin.x, area.end.x):
        # i = (i + 1) % 2
        j = i
        for y in range(area.begin.y, area.end.y):
            # j = (j + 1) % 2
            k = j
            for z in range(area.begin.z, area.end.z):
                k = (k + 1) % 2
                itf.placeBlock(Transform(ivec3(x,y,z), rotation), block1 if k == 0 else block2, replace)
