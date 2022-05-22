from glm import ivec3

from mc.vectorUtil import Rect, addY, dropY, setY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeCuboid
from mc.worldData import WorldData

from structures.util import get_height


def build_foundation_solid(
    itf:                Interface,
    world_data:         WorldData,
    rect:               Rect,
    y:                  int,
    block:              Block,
    ground_penetration: int  = 1,
    always_penetrate:   bool = False
):
    for point in rect.inner:
        build_foundation_column(itf, world_data, addY(point, y), block, ground_penetration, always_penetrate)


def build_foundation_ground_extending(
    itf:        Interface,
    world_data: WorldData,
    vec:        ivec3,
):
    world_data_vec = world_data.to_map_space_3D(itf.transform, vec)
    block_name = world_data.surface_blocks[world_data_vec.x][world_data_vec.z]
    if block_name == "minecraft:grass_block":
        block_name = "dirt"
    # Penetrate the ground to convert grass into dirt
    build_foundation_column(itf, world_data, vec, Block(block_name), ground_penetration=1, always_penetrate=True)


def build_foundation_column(
    itf:                Interface,
    world_data:         WorldData,
    vec:                ivec3,
    block:              Block,
    ground_penetration: int  = 1,
    always_penetrate:   bool = False # Whether to penetrate even no block would be placed otherwise
):
    height = get_height(itf, world_data, dropY(vec))
    bottom_height = height - ground_penetration
    if vec.y >= (bottom_height if always_penetrate else height):
        placeCuboid(itf, setY(vec, bottom_height), vec, block)
