from agents.plot import Plot
from agents.world import World
from mc.block import Block
from mc.nbt_util import sign_nbt
from mc.vectorUtil import Transform, addY, UP, LEFT, FORWARD, dropY, Rect
from mc.interface import Interface
from models import fishing_platform
from structures.util import toCenterTransform, get_random_wood_type


def build_fishing_platform(itf: Interface, world, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    itf.transform.push(rect_translation)

    transform = toCenterTransform(Rect(size=plot.rect.size), dropY(fishing_platform.size), y=-14)
    itf.transform.push(transform)

    substitutions = substitution(world)
    fishing_platform.build(itf, substitutions=substitutions)

    sign = Block(
        "oak_wall_sign",
        facing='north',
        nbt=sign_nbt(line1="I sure hope", line2="there arent", line3="any sea slugs", line4="here")
    )
    itf.placeBlock(UP*19 + LEFT * 6 + FORWARD * 18, sign)

    itf.transform.pop(transform)
    itf.transform.pop(rect_translation)


def substitution(world: World):
    slab = get_random_wood_type(world.world_data) + "_slab"
    planks = get_random_wood_type(world.world_data) + "_planks"
    fence = get_random_wood_type(world.world_data) + "_fence"
    log = "stripped_" + get_random_wood_type(world.world_data) + "_log"
    substitutions = {"minecraft:oak_slab": slab, "minecraft:oak_planks": planks,
                     "minecraft:oak_fence": fence, "minecraft:oak_log": log,
                     "minecraft:blue_wool": world.city_color + "_wool"}
    return substitutions
