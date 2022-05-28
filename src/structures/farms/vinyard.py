import random
import numpy as np
from glm import ivec2, ivec3
from agents.plot import Plot
from mc.block import Block, mix_blocks_into_palette
from mc.geometry import placeArea, placeLine, placeRect, placeXStripedArea, placeZStripedArea
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, to_basis_vector, sum_of_rect
from mc.worldData import WorldData
from structures.util import get_random_wood_type
from agents.world import World


def build_vinyard(itf: Interface, world_data: WorldData, plot: Plot):
    offset = plot.rect.offset
    rect_translation = Transform(addY(offset, 0))
    itf.transform.push(rect_translation)
    wood = get_random_wood_type(world_data)

    berries = mix_blocks_into_palette("sweet_berry_bush[age=3]", 4, "air", 1)
    fences = mix_blocks_into_palette(f"{wood}_fence", 3, "air", 1)
    dirt = mix_blocks_into_palette("dirt", 2, "coarse_dirt", 4, "brown_concrete_powder", 1)

    stripe_direction = bool(random.getrandbits(1)) 

    for x in range(0, plot.rect.size.x):
        for z in range(0, plot.rect.size.y):
            height = world_data.heightmap[offset.x + x, offset.y + z]
            if should_place_berries(x,z,stripe_direction):
                block = berries
            else:
                block = fences
            itf.placeBlock(ivec3(x, height-1, z), dirt)
            itf.placeBlock(ivec3(x, height, z), block)



    # place_function = placeZStripedArea if bool(random.getrandbits(1)) else placeXStripedArea
    # area = plot.rect.toArea(0,1)
    # place_function(itf, area, berries, fences)
    
    itf.transform.pop(rect_translation)

def should_place_berries(x,z,use_x):
    if use_x:
        base_10 = x
    else:
        base_10 = z
    return not np.base_repr(base_10, 3).zfill(2)[-1] == '0'
    