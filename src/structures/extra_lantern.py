import random
from agents.plot import Plot
from mc.vectorUtil import Transform, addY, UP, Rect
from mc.interface import Interface
from models import  park_lantern


def build_extra_lantern(itf: Interface, plot: Plot):
    rotation = random.choice([0, 1, 2, 3])
    rect_translation = Transform(addY(plot.rect.offset, plot.height), rotation=rotation)
    itf.transform.push(rect_translation)
    park_lantern.build(itf)
    itf.transform.pop(rect_translation)

