import random
from agents.plot import Plot
from agents.world import World
from gdpc.block import Block
from gdpc.vector_tools import addY, UP, Rect
from gdpc.transform import Transform
from gdpc.editor import Editor
from models import watchtower_base, watchtower_middle, watchtower_top
from structures.foundation import SolidFoundation
from structures.util import get_random_wood_type


def build_watchtower(editor: Editor, world, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    editor.transform.push(rect_translation)

    substitutions = substitution(world)
    watchtower_base.build(editor, substitutions=substitutions)

    floors = random.randrange(2, 5)

    for i in range(floors):
        editor.transform.push(Transform(UP*7))
        watchtower_middle.build(editor, substitutions=substitutions)

    editor.transform.push(Transform(UP * 7))
    watchtower_top.build(editor, substitutions=substitutions)

    editor.transform.pop(Transform(UP * 7 * (floors + 1)))

    editor.transform.pop(rect_translation)

    # Build foundation
    foundation = SolidFoundation(Block(7 * ["polished_blackstone_bricks"] + ["cracked_polished_blackstone_bricks"]))
    foundation.build(editor, world.world_data, plot.rect, plot.height -1)


def substitution(world: World):
    planks = get_random_wood_type(world.world_data) + "_planks"
    log = get_random_wood_type(world.world_data) + "_log"
    slab = get_random_wood_type(world.world_data) + "_slab"
    stone = 7 * ["polished_blackstone_bricks"] + ["cracked_polished_blackstone_bricks"]
    substitutions = {"minecraft:stone_bricks": ["stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks"],
                     "minecraft:flower_pot": ["flower_pot", "potted_oxeye_daisy", "potted_orange_tulip", "potted_poppy",
                                              "lantern",
                                              "lantern", "air", "air", "air", "cobweb"],
                     "minecraft:oak_planks": planks, "minecraft:oak_slab": slab, "minecraft:oak_log": log,
                     "minecraft:cracked_polished_blackstone_bricks": stone,
                     "minecraft:blue_wool": world.city_color + "_wool",
                     "minecraft:blue_wall_banner": world.city_color + "_wall_banner"}

    return substitutions
