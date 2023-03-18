from agents.plot import Plot
from agents.world import World
from gdpc.block import Block
from gdpc.minecraft_tools import signBlock
from gdpc.vector_tools import addY, UP, EAST, SOUTH, dropY, Rect
from gdpc.transform import Transform
from gdpc.editor import Editor
from models import fishing_platform
from structures.util import centerTransform, get_random_wood_type


def build_fishing_platform(editor: Editor, world, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    editor.transform.push(rect_translation)

    transform = centerTransform(Rect(size=plot.rect.size), dropY(fishing_platform.size), y=-14)
    editor.transform.push(transform)

    substitutions = substitution(world)
    fishing_platform.build(editor, substitutions=substitutions)

    sign = signBlock(
        "oak",
        wall=True,
        facing='north',
        line1="I sure hope", line2="there arent", line3="any sea slugs", line4="here"
    )
    editor.placeBlock(UP*19 + EAST * 6 + SOUTH * 18, sign)

    editor.transform.pop(transform)
    editor.transform.pop(rect_translation)


def substitution(world: World):
    slab = get_random_wood_type(world.world_data) + "_slab"
    planks = get_random_wood_type(world.world_data) + "_planks"
    fence = get_random_wood_type(world.world_data) + "_fence"
    log = "stripped_" + get_random_wood_type(world.world_data) + "_log"
    substitutions = {"minecraft:oak_slab": slab, "minecraft:oak_planks": planks,
                     "minecraft:oak_fence": fence, "minecraft:oak_log": log,
                     "minecraft:blue_wool": world.city_color + "_wool"}
    return substitutions
