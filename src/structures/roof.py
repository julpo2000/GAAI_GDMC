from dataclasses import dataclass
from glm import ivec2, ivec3

from mc.vectorUtil import Area, Rect, Transform, addY, rotateSize2D, rotatedAreaTransform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea


class Roof():
    """ Base class for roofs """

    def build(self, itf: Interface, rect: Rect, y: int, vertical: bool = False):
        """ Builds a roof. [rect] and [y] should specify a rect one block above a ceiling. """
        rotation = 1 if vertical else 0
        transform = rotatedAreaTransform(rect.toArea(y), rotation)
        size = rotateSize2D(rect.size, rotation)

        itf.transform.push(transform)
        self.build_local(itf, size)
        itf.transform.pop(transform)


    def build_local(self, itf: Interface, size: ivec2):
        """ Builds a horizontal roof of size [size]. Should be overridden by derived classes. """
        raise NotImplementedError()


@dataclass
class BasicRoof(Roof):
    """ A basic A-frame roof. Extends one block outside [rect], and one block below [y].
        The tips at the ends of the roof extend one block further.
        Works for both even and odd roofs! """

    # The stairs blocks will be rotated appropriately
    block_stairs_outer: Block = Block("stone_brick_stairs", facing="south")
    block_stairs_inner: Block = Block("stone_brick_stairs", facing="north", otherData="half=top")
    block_below_top:    Block = Block("stone_bricks")
    block_top:          Block = Block("stone_brick_slab")
    block_side_wall:    Block = Block("white_terracotta")
    side_wall_indent:   int   = 1


    def build_local(self, itf: Interface, size: ivec2):
        block_stairs_outer_flipped = self.block_stairs_outer.rotated(2)
        block_stairs_inner_flipped = self.block_stairs_inner.rotated(2)

        rect = Rect(size=size).dilated(1)
        size = rect.size
        transform = Transform(addY(rect.offset, -1))

        itf.transform.push(transform)

        is_odd = (size.y % 2 != 0)
        half_size_z = (size.y-1) // 2

        # Place stairs segments

        for x in range(size.x):
            for dy in range(half_size_z):
                for sign in [-1, 1]:
                    z = ((sign+1)/2)*(size.y-1) - sign*dy
                    itf.placeBlock(
                        ivec3(x, dy, z),
                        self.block_stairs_outer if sign == -1 else block_stairs_outer_flipped
                    )
                    if dy != 0 or x in [0, size.x-1]:
                        itf.placeBlock(
                            ivec3(x, dy, z - sign),
                            self.block_stairs_inner if sign == -1 else block_stairs_inner_flipped
                        )
                    if x in [1 + self.side_wall_indent, size.x - 1 - self.side_wall_indent] and dy >= 1:
                        placeArea(
                            itf,
                            Area(ivec3(x, 1, z - sign), ivec3(1, dy, 1)),
                            self.block_side_wall
                        )

        # Place middle

        if is_odd:
            placeArea(
                itf,
                Area(ivec3(0, half_size_z-1, half_size_z), ivec3(size.x, 1, 1)),
                self.block_below_top
            )

        placeArea(
            itf,
            Area(ivec3(-1, half_size_z, half_size_z), ivec3(size.x+2, 1, (1 if is_odd else 2))),
            self.block_top
        )

        itf.transform.pop(transform)
