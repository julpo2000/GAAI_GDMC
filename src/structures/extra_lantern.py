import random
from agents.plot import Plot
from mc.vectorUtil import Transform, addY, dropY
from mc.interface import Interface
from models import  park_lantern
from structures.util import toFittingRotationCenterTransform


def build_extra_lantern(itf: Interface, plot: Plot):
    transform = toFittingRotationCenterTransform(plot.rect, dropY(park_lantern.size), plot.height)
    itf.transform.push(transform)
    park_lantern.build(itf)
    itf.transform.pop(transform)
