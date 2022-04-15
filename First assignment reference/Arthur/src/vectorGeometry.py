from gdpc import geometry
from gdpc import interface

from block import Block
from vectorInterface import VectorInterface as VInterface
from vectors import Vec3


def placeLine(first: Vec3, last: Vec3, block: Block, rotation: int = 0, replace=None, vitf: VInterface = VInterface()):
    globalFirst = vitf.transform.mul(first)
    globalLast  = vitf.transform.mul(last)
    globalRotation = rotation + vitf.transform.rotation % 4 # We cannot interpolate rotations, so we take only one
    geometry.placeLine(
        globalFirst[0], globalFirst[1], globalFirst[2],
        globalLast [0], globalLast [1], globalLast [2],
        block.toString(globalRotation),
        replace
    )
    interface.sendBlocks()


def placeCuboid(first: Vec3, last: Vec3, block: Block, rotation: int = 0, replace=None, hollow: bool = False, vitf: VInterface = VInterface()):
    globalFirst = vitf.transform.mul(first)
    globalLast  = vitf.transform.mul(last)
    globalRotation = rotation + vitf.transform.rotation % 4 # We cannot interpolate rotations, so we take only one
    geometry.placeCuboid(
        globalFirst[0], globalFirst[1], globalFirst[2],
        globalLast [0], globalLast [1], globalLast [2],
        block.toString(globalRotation),
        replace, hollow
    )
    interface.sendBlocks()

# def placeArea(area: Area, block: Block, rotation: int = 0, replace = None, hollow: bool = False, itf: interface.Interface = interface.globalinterface):
#     placeCuboid(area.begin(),)
