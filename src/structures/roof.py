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

    # The "main" blocks will be flipped appropriately
    block_main_outer:     Block = Block("stone_brick_stairs", facing="south")
    block_main_outer_rim: Block = Block("stone_brick_stairs", facing="south")
    block_main_inner:     Block = Block("stone_brick_stairs", facing="north", otherData="half=top")
    block_main_inner_rim: Block = Block("stone_brick_stairs", facing="north", otherData="half=top")
    block_below_top:      Block = Block("stone_bricks")
    block_top:            Block = Block("stone_brick_slab")
    block_side_wall:      Block = Block("white_terracotta")
    side_wall_indent:     int   = 1


    def build_local(self, itf: Interface, size: ivec2):
        block_main_outer_flipped     = self.block_main_outer    .transformed(2)
        block_main_outer_rim_flipped = self.block_main_outer_rim.transformed(2)
        block_main_inner_flipped     = self.block_main_inner    .transformed(2)
        block_main_inner_rim_flipped = self.block_main_inner_rim.transformed(2)

        rect = Rect(size=size).dilated(1)
        size = rect.size
        transform = Transform(addY(rect.offset, -1))

        itf.transform.push(transform)

        is_odd = (size.y % 2 != 0)
        half_size_z = (size.y-1) // 2

        # Place stairs segments

        for x in range(size.x):
            for dy in range(half_size_z):
                if x in [0, size.x-1] or dy == 0:
                    blocks_main_outer = (self.block_main_outer_rim, block_main_outer_rim_flipped)
                    blocks_main_inner = (self.block_main_inner_rim, block_main_inner_rim_flipped)
                else:
                    blocks_main_outer = (self.block_main_outer, block_main_outer_flipped)
                    blocks_main_inner = (self.block_main_inner, block_main_inner_flipped)
                do_side_wall = (x in [1 + self.side_wall_indent, size.x - 1 - self.side_wall_indent]) and dy >= 1

                for sign in [-1, 1]:
                    current_block_outer = blocks_main_outer[0] if sign == -1 else blocks_main_outer[1]
                    current_block_inner = blocks_main_inner[0] if sign == -1 else blocks_main_inner[1]

                    z = ((sign+1)/2)*(size.y-1) - sign*dy

                    itf.placeBlock(ivec3(x, dy, z), current_block_outer)

                    if dy != 0 or x in [0, size.x-1]:
                        itf.placeBlock(ivec3(x, dy, z - sign), current_block_inner)

                    if do_side_wall:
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
