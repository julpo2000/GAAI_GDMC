import random

from glm import ivec3

from agents.plot import Plot
from agents.world import World
from mc.block import Block
from mc.geometry import placeRect
from mc.nbt_util import sign_nbt
from mc.vectorUtil import Transform, addY, UP, LEFT, FORWARD
from mc.interface import Interface
from models import fishing_platform


def build_fishing_platform(itf: Interface, world, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    itf.transform.push(rect_translation)

    transform = Transform(ivec3(plot.rect.size.x // 2 - fishing_platform.size.x // 2, -14, plot.rect.size.y // 2 - fishing_platform.size.z // 2))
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
    # TODO: use build area wood, (also replace fences and logs possibly probably should use stripped logs)
    slab = random.choice(["oak_slab", "dark_oak_slab", "birch_slab"])
    planks = random.choice(["oak_planks", "birch_planks", "dark_oak_planks", "acacia_planks"])
    substitutions = {"minecraft:oak_slab": slab, "minecraft:oak_planks": planks,
                     "minecraft:blue_wool": world.city_color + "_wool"}
    return substitutions
