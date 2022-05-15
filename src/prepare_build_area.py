from glm import ivec2, ivec3
from mc.geometry import placeList, placeRect, placeLine, placeCuboid
from mc.vectorUtil import Transform, addY, vecString, line_to_pixels, Area, Rect
from mc.interface import Interface, getBuildArea
from mc.worldData import WorldData
from agents.world import World
from util.range import Range
import numpy as np
from mc.block import Block
from mc.static_block_lists import LAVA_BLOCKS


def prepare_build_area(itf, world_data: WorldData):
    remove_surface_lava(itf, world_data)
    itf.sendBufferedBlocks()


def remove_surface_lava(itf, world_data):
    lava_blocks = []
    fire_blocks = []
    build_rect = world_data.build_rect

    for position in build_rect.inner:
        surface_height = world_data.heightmap[position.x - build_rect.offset.x, position.y - build_rect.offset.y]

        for height in range(surface_height - 20, surface_height + 20):
            block = world_data.world_slice.getBlockAt(position.x, height, position.y)
            if block in LAVA_BLOCKS:
                lava_blocks.append(ivec3(position.x, height, position.y))
            if block == 'minecraft:fire':
                fire_blocks.append(ivec3(position.x, height, position.y))

    placeList(itf, lava_blocks, Block('cobblestone'))
    placeList(itf, fire_blocks, Block('air'))





