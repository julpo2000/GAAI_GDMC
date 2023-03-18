from glm import ivec2

from gdpc.vector_tools import dropY, Rect
from gdpc.editor import Editor
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import fittingRotationCenterTransform
from structures.foundation import GroundExtendingFoundation

from models import  park_lantern


def build_extra_lantern(editor: Editor, world_data: WorldData, plot: Plot):
    transform = fittingRotationCenterTransform(plot.rect, dropY(park_lantern.size), plot.height)
    editor.transform.push(transform)

    foundation = GroundExtendingFoundation()
    foundation.build(editor, world_data, Rect((dropY(park_lantern.size) - 1)/2, ivec2(1,1)), -1)
    park_lantern.build(editor)

    editor.transform.pop(transform)
