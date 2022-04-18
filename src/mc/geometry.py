"""
Wrappers around gdpc v5.0 that work with vectors
"""

from glm import ivec3
from gdpc import geometry

from .block import Block
from .interface import Interface


def placeLine(itf: Interface, first: ivec3, last: ivec3, block: Block, rotation: int = 0, replace=None):
    globalFirst = itf.transform * first
    globalLast  = itf.transform * last
    globalRotation = (rotation + itf.transform.rotation) % 4 # We cannot interpolate rotations, so we take only one
    geometry.placeLine(
        globalFirst.x, globalFirst.y, globalFirst.z,
        globalLast .x, globalLast .z, globalLast .z,
        block.toString(globalRotation),
        replace,
        interface = itf.gdpcInterface
    )


def placeCuboid(itf: Interface, first: ivec3, last: ivec3, block: Block, rotation: int = 0, replace=None, hollow: bool = False):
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
