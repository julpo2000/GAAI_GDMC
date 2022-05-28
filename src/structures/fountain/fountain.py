import random
from agents.plot import Plot
from agents.world import World
from mc.vectorUtil import Transform, addY, UP
from mc.interface import Interface
from models import fountain1
from structures.util import get_random_wood_type


def build_fountain(itf: Interface, world, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height - 1))
    itf.transform.push(rect_translation)

    fountain1.build(itf)

    itf.transform.pop(rect_translation)

