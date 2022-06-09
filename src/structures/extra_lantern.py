from glm import ivec2

from mc.vectorUtil import dropY, Rect
from mc.interface import Interface
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import fittingRotationCenterTransform
from structures.foundation import GroundExtendingFoundation

from models import  park_lantern



def build_extra_lantern(itf: Interface, world_data: WorldData, plot: Plot):
    transform = fittingRotationCenterTransform(plot.rect, dropY(park_lantern.size), plot.height)
    itf.transform.push(transform)

    foundation = GroundExtendingFoundation()
    foundation.build(itf, world_data, Rect((dropY(park_lantern.size) + 1)/2, ivec2(1,1)), -1)
    park_lantern.build(itf)

    itf.transform.pop(transform)
