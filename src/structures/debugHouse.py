from glm import ivec2, ivec3

from util.util import eprint

from gdpc.vector_tools import Box, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox

from structures.util import bottomToDoorTransform

from models import doorLeft


class DebugHouse:
    """ A plain wooden box that fills the entire plot. For debug purposes. """

    def build(self, editor: Editor, rect: Rect, floorY: int, doorPosition: ivec2):
        transform, size, doorX = bottomToDoorTransform(rect, doorPosition, floorY)

        if size.x < 5 or size.y < 5:
            eprint("debugHouse: plot too small!")
            return

        editor.transform.push(transform)
        self.buildLocal(editor, size, doorX)
        editor.transform.pop(transform)


    def buildLocal(self, editor: Editor, size: ivec2, doorX: int):
        size3D = addY(size, 5)
        placeBox(editor, Box(size=size3D), Block("oak_planks"), hollow = True)
        placeBox(editor, Box(ivec3(1,1,1), size3D-2), Block("air"))
        doorLeft.build(editor, Transform(ivec3(doorX, 1, 0)))
