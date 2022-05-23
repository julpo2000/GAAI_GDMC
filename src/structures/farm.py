from glm import ivec2
import numpy as np
from mc.vectorUtil import UP, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRectOutline, placeXStripedArea, placeList
from mc.worldData import WorldData
from structures.foundation import GroundExtendingFoundation


class Farm:

    def build(self, itf: Interface, rect: Rect, world_data: WorldData):
        # self.floorY = floorY
        self.rect = rect
        self.itf = itf
        # self.itf.transform.push(Transform(UP * self.floorY))
        log = Block("oak_log")
        water = Block("water")
        farmland = Block("farmland", otherData="moisture=7")
        wheat = Block("wheat", otherData="age=7")

        # change the blocks above to air if they are not air
        area_air = rect.toArea(1, 60).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air, offset=itf.transform.translation)
        placeList(itf, blocks_to_replace, Block("air"))

        GroundExtendingFoundation().build(self.itf, world_data, rect, -1)
        bottom = rect.eroded().toArea(-1, 1)
        placeArea(self.itf, bottom, Block("dirt"))

        placeRectOutline(self.itf, rect, 0, log)
        area = rect.eroded(1).toArea(0,1)
        placeArea(self.itf, area, water)
        placeXStripedArea(self.itf, area, farmland, water)
        area.begin.y +=1
        placeXStripedArea(self.itf, area, wheat)
