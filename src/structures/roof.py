from typing import List, Union
from glm import ivec3

from mc.vectorUtil import Area, Rect, rotateSize2D, rotatedAreaTransform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRect


def build_basic_roof(
    itf:                 Interface,
    rect:                Rect,
    y:                   int,
    palette_roof_stairs: Union[str, List[str]] = "stone_brick_stairs",
    palette_roof_full:   Union[str, List[str]] = "stone_bricks",
    palette_roof_slab:   Union[str, List[str]] = "stone_brick_slab",
    palette_side_wall:   Union[str, List[str]] = "white_terracotta",
    side_wall_indent:    int                   = 1,
    vertical:            bool                  = False
):
    """ Builds a basic A-frame roof. Extends one block outside [rect], and one block below [y].
        The tips at the ends of the roof extend one block further.
        Works for both even and odd roofs! """

    rect = rect.dilated(1)

    rotation = 1 if vertical else 0
    transform = rotatedAreaTransform(rect.toArea(offsetY=y-1), rotation)
    size = rotateSize2D(rect.size, rotation)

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
                    Block(palette_roof_stairs, facing = ("north" if sign == 1 else "south"))
                )
                if dy != 0 or x in [0, size.x-1]:
                    itf.placeBlock(
                        ivec3(x, dy, z - sign),
                        Block(palette_roof_stairs, facing = ("south" if sign == 1 else "north"), otherData="half=top")
                    )
                if x in [1 + side_wall_indent, size.x - 1 - side_wall_indent] and dy >= 1:
                    placeArea(
                        itf,
                        Area(ivec3(x, 1, z - sign), ivec3(1, dy, 1)),
                        Block(palette_side_wall)
                    )

    # Place middle

    if is_odd:
        placeArea(
            itf,
            Area(ivec3(0, half_size_z-1, half_size_z), ivec3(size.x, 1, 1)),
            Block(palette_roof_full)
        )

    placeArea(
        itf,
        Area(ivec3(-1, half_size_z, half_size_z), ivec3(size.x+2, 1, (1 if is_odd else 2))),
        Block(palette_roof_slab)
    )


    itf.transform.pop(transform)
