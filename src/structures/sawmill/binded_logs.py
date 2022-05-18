from glm import ivec3


from mc.vectorUtil import FORWARD, LEFT, UP, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeLine


class BindedLogs:
    """ A small pile of logs bound up with rails. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, itf: Interface, rect: Rect):
        self.itf = itf
        self.rect = rect
        # -1 because of exclusive rect
        length = rect.size.x-1
        height = int((rect.size.y-1)/2)

        self.itf.transform.push(Transform(FORWARD))
        self.build_logs(height, length)
        self.itf.transform.pop(Transform(FORWARD))
        self.itf.transform.push(Transform(LEFT))
        for i in range(int(length/2)):
            self.itf.transform.push(Transform(LEFT * 2 * i))
            self.build_rails(height)
            self.itf.transform.pop(Transform(LEFT * 2 * i))
        self.itf.transform.pop(Transform(LEFT))

    def build_logs(self, height, length):
        for w,h in enumerate(range(height * 2 - 1)):
            self.itf.transform.push(Transform(FORWARD * w))
            
            if h >= height:
                h = height - (h - height + 2)

            for i in range(h + 1):
                self.itf.transform.push(Transform(UP * i))
                self.build_log(length)
                self.itf.transform.pop(Transform(UP * i))

            self.itf.transform.pop(Transform(FORWARD * w))

    def build_log(self, length):
        begin = addY(self.rect.begin, 0)
        end = ivec3(begin)
        end.x += length
        placeLine(self.itf, begin, end - LEFT, Block(f"{self.wood}_log", "x"))

    def build_rails(self, height):
        for w,h in enumerate(range(height * 2 + 1)):
            shape = "ascending_south"
            if h > height:
                h = height - (h - height)
                shape = "ascending_north"
            if h == height:
                shape = "north_south"

            self.itf.placeBlock(ivec3(0,h,w), Block("rail", otherData=f"shape={shape}"))
