from dataclasses import dataclass
from glm import ivec3

from mc.vectorUtil import Rect, addY, dropY, setY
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


class GroundExtendingFoundation(ColumnWiseFoundation):
    """ A solid foundation that extends the ground """

    def build_column(self, itf: Interface, world_data: WorldData, vec: ivec3):
        world_data_vec = world_data.to_map_space_3D(itf.transform, vec)
        block_name = world_data.surface_blocks[world_data_vec.x][world_data_vec.z]
        if block_name == "minecraft:grass_block":
            block_name = "dirt"
        # Penetrate the ground to convert grass into dirt
        solid_foundation = SolidFoundation(Block(block_name), ground_penetration=1, always_penetrate=True)
        solid_foundation.build_column(itf, world_data, vec)
