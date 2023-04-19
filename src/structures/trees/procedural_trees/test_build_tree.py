from agents.plot import Plot
from agents.world import World
from gdpc.editor import Editor
from gdpc.vector_tools import Rect, addY
from gdpc.transform import Transform
from mc.worldData import WorldData
from structures.trees.procedural_trees.procedural_tree import ProceduralTree
from structures.trees.procedural_trees.tree_presets import DEFAULT_LARGE_OAK, DEFAULT_MEDIUM_OAK,\
    DEFAULT_SMALL_OAK, DEFAULT_MASSIVE_OAK
from structures.trees.procedural_trees.tree_presets import DEFAULT_SMALL_SPRUCE, DEFAULT_MEDIUM_SPRUCE, DEFAULT_LARGE_SPRUCE
from structures.trees.procedural_trees.tree_presets import DEFAULT_SMALL_BIRCH, DEFAULT_MEDIUM_BIRCH, DEFAULT_LARGE_BIRCH

def main():
    editor = Editor(multithreading=False, buffering=True)
    build_rect = editor.getBuildArea().toRect()
    world_data = WorldData(build_rect.dilated(dilation=3), debug_plot=False)
    world_data.wood_types.append("spruce")
    world = World(build_rect=build_rect, world_data=world_data)
    print(f"Build area: {build_rect}")
    middle = build_rect.middle - build_rect.offset
    floorY = world_data.heightmap[middle.x, middle.y]
    editor.transform.push(Transform(addY(build_rect.begin, floorY)))
    world_data.wood_types = ["oak", "birch", "spruce", "acacia", "dark_oak", "jungle"]
    plot = Plot(Rect(offset=build_rect.begin, size=build_rect.size), height=0, name="",
                road_edge=None, road_id=None, door=None)
    run_building(world, world_data, editor, plot)



def run_building(world, world_data, editor, plot):
    tree_settings = DEFAULT_LARGE_OAK
    tree_settings.random_seed = None
    test = ProceduralTree(world, world_data, plot, tree_settings)
    test.build(editor)


if __name__ == '__main__':
    main()
