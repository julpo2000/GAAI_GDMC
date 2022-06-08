from glm import ivec2, ivec3

from mc.vectorUtil import Rect
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeCuboid
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import bottomToRoadTransform, get_random_wood_type
from structures.foundation import GroundExtendingFoundation


BENCH_SIZE   = ivec2(3,2)


def build_bench(itf: Interface, world_data: WorldData, world: World, plot: Plot):
    transform, size = bottomToRoadTransform(plot.rect, world, plot.height)
    if size != BENCH_SIZE: return # The bench plot was placed vertically to a road
    itf.transform.push(transform)

    foundation = GroundExtendingFoundation(keep_grass=True)
    foundation.build(itf, world_data, Rect(size=BENCH_SIZE), -1)

    wood = get_random_wood_type(world_data)

    itf.placeBlock(ivec3(0,0,1), Block(wood+"_stairs", facing="east", otherData="half=top"))
    itf.placeBlock(ivec3(2,0,1), Block(wood+"_stairs", facing="west", otherData="half=top"))
    itf.placeBlock(ivec3(1,0,1), Block(wood+"_slab",                  otherData="type=top"))
    placeCuboid(itf, ivec3(0,1,1), ivec3(2,1,1), Block(wood+"_trapdoor", facing="north", otherData="half=bottom,open=true"))

    itf.transform.pop(transform)
