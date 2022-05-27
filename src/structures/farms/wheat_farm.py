import random
import numpy as np
from glm import ivec2, ivec3
from agents.plot import Plot
from mc.block import Block
from mc.geometry import placeArea, placeLine, placeRect
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, to_basis_vector, sum_of_rect
from mc.worldData import WorldData
from agents.world import World


def build_wheat_farm(itf: Interface, world_data: WorldData, plot: Plot):
    offset = plot.rect.offset
    rect_translation = Transform(addY(offset, 0))
    itf.transform.push(rect_translation)

    water_interval = 5

    for x in range(0, plot.rect.size.x):
        for z in range(0, plot.rect.size.y):
            height = world_data.heightmap[offset.x + x, offset.y + z]
            if x % water_interval == 0 and z % water_interval == 0:
                # place farmland around watering hole
                # TODO: this will spill outside its plot, idk how else to prevent water from escaping though
                place_farm_stack(itf, x + 1, z, height)
                place_farm_stack(itf, x - 1, z, height)
                place_farm_stack(itf, x, z + 1, height)
                place_farm_stack(itf, x, z - 1, height)

                place_water_stack(itf, x, z, height)

            elif not ((x % water_interval == 0 and z % water_interval == 1) or (x % water_interval == 1 and z % water_interval == 0)):
                place_farm_stack(itf, x, z, height)

    itf.transform.pop(rect_translation)


def place_farm_stack(itf: Interface, x, z, height):
    wheat = Block(["wheat[age=7]", "wheat[age=6]", "wheat[age=5]"])
    farm_land = Block("farmland", otherData="moisture=7")

    itf.placeBlock(Transform(ivec3(x, height - 1, z)), farm_land)
    itf.placeBlock(Transform(ivec3(x, height, z)), wheat)
    itf.placeBlock(Transform(ivec3(x, height + 1, z)), Block("minecraft:air"))


def place_water_stack(itf: Interface, x, z, height):
    water = Block("minecraft:oak_slab", otherData="type=top, waterlogged=true")

    itf.placeBlock(Transform(ivec3(x, height - 1, z)), water)
    itf.placeBlock(Transform(ivec3(x, height, z)), Block("minecraft:air"))
    itf.placeBlock(Transform(ivec3(x, height + 1, z)), Block("minecraft:air"))