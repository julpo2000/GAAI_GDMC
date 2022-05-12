from glm import ivec2, ivec3

from util.util import eprint

from mc.vectorUtil import Area, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea

from structures.util import doorToBottomTransform

from models import doorLeft


class DebugHouse:
    """ A plain wooden box that fills the entire plot. For debug purposes. """

    def build(self, itf: Interface, rect: Rect, floorY: int, doorPosition: ivec2):
        transform, size, doorX = doorToBottomTransform(rect, doorPosition)
        transform.translation.y += floorY

        if size.x < 5 or size.y < 5:
            eprint("debugHouse: plot too small!")
            return

        itf.transform.push(transform)
        self.buildLocal(itf, size, doorX)
        itf.transform.pop(transform)


    def buildLocal(self, itf: Interface, size: ivec2, doorX: int):
        size3D = addY(size, 5)
        placeArea(itf, Area(size=size3D), Block("oak_planks"), hollow = True)
        placeArea(itf, Area(ivec3(1,1,1), size3D-2), Block("air"))
        doorLeft.build(itf, Transform(ivec3(doorX, 1, 0)))
