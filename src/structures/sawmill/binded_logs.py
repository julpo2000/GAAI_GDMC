from glm import ivec3


from gdpc.vector_tools import SOUTH, EAST, UP, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeLine


class BindedLogs:
    """ A small pile of logs bound up with rails. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, editor: Editor, rect: Rect):
        self.editor = editor
        self.rect = rect
        # -1 because of exclusive rect
        length = rect.size.x-1
        height = int((rect.size.y-1)/2)

        self.editor.transform.push(Transform(SOUTH))
        self.build_logs(height, length)
        self.editor.transform.pop(Transform(SOUTH))
        self.editor.transform.push(Transform(EAST))
        for i in range(int(length/2)):
            self.editor.transform.push(Transform(EAST * 2 * i))
            self.build_rails(height)
            self.editor.transform.pop(Transform(EAST * 2 * i))
        self.editor.transform.pop(Transform(EAST))

    def build_logs(self, height, length):
        for w,h in enumerate(range(height * 2 - 1)):
            self.editor.transform.push(Transform(SOUTH * w))
            
            if h >= height:
                h = height - (h - height + 2)

            for i in range(h + 1):
                self.editor.transform.push(Transform(UP * i))
                self.build_log(length)
                self.editor.transform.pop(Transform(UP * i))

            self.editor.transform.pop(Transform(SOUTH * w))

    def build_log(self, length):
        begin = addY(self.rect.begin, 0)
        end = ivec3(begin)
        end.x += length
        placeLine(self.editor, begin, end - EAST, Block(f"{self.wood}_log", states={"axis": "x"}))

    def build_rails(self, height):
        for w,h in enumerate(range(height * 2 + 1)):
            shape = "ascending_south"
            if h > height:
                h = height - (h - height)
                shape = "ascending_north"
            if h == height:
                shape = "north_south"

            self.editor.placeBlock(ivec3(0,h,w), Block("rail", states={"shape": shape}))
