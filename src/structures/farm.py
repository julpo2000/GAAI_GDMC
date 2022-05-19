from glm import ivec2
import numpy as np
from mc.vectorUtil import UP, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRectOutline, placeXStripedArea

class Farm:
    

    def build(self, itf: Interface, rect: Rect):
        # self.floorY = floorY
        self.rect = rect
        self.itf = itf
        # self.itf.transform.push(Transform(UP * self.floorY))
        log = Block("oak_log")
        water = Block("water")
        farmland = Block("farmland", otherData="moisture=7")
        wheat = Block("wheat", otherData="age=7")
        area = rect.toArea(0,1)
        placeRectOutline(self.itf, rect, 0, log)
        area = rect.eroded(1).toArea(0,1)
        placeArea(self.itf, area, water)
        placeXStripedArea(self.itf, area, farmland, water)
        area.begin.y +=1
        placeXStripedArea(self.itf, area, wheat)