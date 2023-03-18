from glm import ivec2, ivec3

from gdpc.vector_tools import Rect
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeCuboid
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import bottomToRoadTransform, get_random_wood_type
from structures.foundation import GroundExtendingFoundation


BENCH_SIZE   = ivec2(3,2)


def build_bench(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    transform, size = bottomToRoadTransform(plot.rect, world, plot.height)
    if size != BENCH_SIZE: return # The bench plot was placed vertically to a road
    editor.transform.push(transform)

    foundation = GroundExtendingFoundation(keep_grass=True)
    foundation.build(editor, world_data, Rect(size=BENCH_SIZE), -1)

    wood = get_random_wood_type(world_data)

    editor.placeBlock(ivec3(0,0,1), Block(wood+"_stairs", states={"facing": "east", "half": "top"}))
    editor.placeBlock(ivec3(2,0,1), Block(wood+"_stairs", states={"facing": "west", "half": "top"}))
    editor.placeBlock(ivec3(1,0,1), Block(wood+"_slab", states={"type": "top"}))
    placeCuboid(editor, ivec3(0,1,1), ivec3(2,1,1), Block(wood+"_trapdoor", states={"facing": "north", "half": "bottom", "open": "true"}))

    editor.transform.pop(transform)
