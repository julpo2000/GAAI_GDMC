from typing import List, Union
from dataclasses import dataclass
from glm import ivec2, ivec3

from mc.vectorUtil import Area, Rect, addY, dropY, rotateSize2D, rotatedAreaTransform, setY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeCuboid
from mc.worldData import WorldData

from structures.util import get_height


class Foundation():
    def build(self, itf: Interface, world_data: WorldData, rect: Rect, y: int):
        raise NotImplementedError()


class ColumnWiseFoundation(Foundation):
    def build(self, itf: Interface, world_data: WorldData, rect: Rect, y: int):
        for point in rect.inner:
            self.build_column(itf, world_data, addY(point, y))

    def build_column(self, itf: Interface, world_data: WorldData, vec: ivec3):
        raise NotImplementedError()


@dataclass
class SolidFoundation(ColumnWiseFoundation):
    """" A completely solid foundation """

    block:              Block
    ground_penetration: int  = 1
    always_penetrate:   bool = False

    def build_column(self, itf: Interface, world_data: WorldData, vec: ivec3):
        height = get_height(itf, world_data, dropY(vec))
        bottom_height = height - self.ground_penetration
        if vec.y >= (bottom_height if self.always_penetrate else height):
            placeCuboid(itf, setY(vec, bottom_height), vec, self.block)


@dataclass
class GroundExtendingFoundation(ColumnWiseFoundation):
    """ A solid foundation that extends the ground """

    def build_column(self, itf: Interface, world_data: WorldData, vec: ivec3):
        world_data_vec = world_data.to_map_space_3D(itf.transform, vec)
        block_name = world_data.surface_blocks[world_data_vec.x][world_data_vec.z]
        if block_name in ["minecraft:grass_block", "minecraft:water"]:
            block_name = "dirt"
        # Penetrate the ground to convert grass into dirt
        solid_foundation = SolidFoundation(Block(block_name), ground_penetration=1, always_penetrate=True)
        solid_foundation.build_column(itf, world_data, vec)


@dataclass
class IndentedFoundation(Foundation):
    """ A foundation that is indented by one block """

    block_inner:        Block
    block_pillars:      Block
    block_name_stairs:  Union[str, List[str]]
    ground_penetration: int  = 1
    always_penetrate:   bool = False

    def build(self, itf: Interface, world_data: WorldData, rect: Rect, y: int):
        inner_foundation  = SolidFoundation(self.block_inner,   self.ground_penetration, self.always_penetrate)
        pillar_foundation = SolidFoundation(self.block_pillars, self.ground_penetration, self.always_penetrate)

        # Build inner foundation
        inner_foundation.build(itf, world_data, rect.eroded(), y)

        # Build pillars and stairs
        for rotation in [0,1,2,3]:
            transform = rotatedAreaTransform(Area(size=addY(rect.size)), rotation)
            itf.transform.push(transform)
            # Build pillar
            pillar_foundation.build_column(itf, world_data, ivec3(0, y, 0))
            # Build stairs line
            for x in range(1, rotateSize2D(rect.size, rotation).x - 1):
                if get_height(itf, world_data, ivec2(x, 0)) <= y:
                    itf.placeBlock(
                        ivec3(x, y, 0),
                        Block(self.block_name_stairs, facing="south", otherData="half=top")
                    )
            itf.transform.pop(transform)
