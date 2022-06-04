import random
from typing import List
from glm import ivec2, ivec3
import numpy as np
from agents.plot import Plot
from mc.block import Block
from mc.geometry import placeArea
from mc.interface import Interface
from mc.vectorUtil import XYZ, Area, Rect, Transform, addY, dropY, rotateSize2D, rotateXZ, rotatedAreaTransform2
from structures.furniture.bed import Bed
from structures.furniture.clock import Clock
from structures.furniture.kitchen import Kitchen
from structures.furniture.metal_workshop import MetalWorkshop
from structures.furniture.piano import Piano
from structures.furniture.table import Table
from structures.furniture.workbench import Workbench
from structures.furniture.shelf import Shelf
from dataclasses import dataclass

@dataclass
class Furniture:
    object: object
    rotation: int
    effective_rect: Rect
    unrotated_rect: Rect
    is_dummy: bool = False

class Interior:
    def __init__(self, area: Area, wood_type: str, used_furniture: List[object] = None, dummy_furniture: List[Rect] = None):
        self.area = area
        self.wood_type = wood_type
        if used_furniture is None:
            used_furniture = self.select_furniture()
        self.furnitures: List[Furniture] = []
        # add pre-existing objects
        if dummy_furniture:
            for dummy in dummy_furniture:
                self.furnitures.append(Furniture(object=None, rotation=0, effective_rect=dummy, unrotated_rect=dummy, is_dummy=True))
        self.model_interior(used_furniture) # No building, just filling objects[]


    def select_furniture(self):
        all_furniture = [Table(self.wood_type), Kitchen(), MetalWorkshop(), Clock(self.wood_type),
            Workbench(self.wood_type), Shelf(self.wood_type), Piano(self.wood_type), Bed()]
        n_furniture = 1 + int(self.area.toRect().area/16)
        should_replace = n_furniture > len(all_furniture)
        used_furniture = np.random.choice(all_furniture, n_furniture, should_replace)
        return used_furniture


    def model_interior(self, used_furniture: List[object]) -> None:
        for furniture in used_furniture:
            # 50 attempts to place object.
            for _ in range(50):
                rotation = random.randint(0,3)
                effective_rect, unrotated_rect = self.get_furniture_rects(furniture, rotation)
                pos = self.get_random_pos(effective_rect)
                if pos is None:
                    continue
                effective_rect.begin += pos
                unrotated_rect.begin += pos
                if self.collides(effective_rect):
                    continue
                new_furniture = Furniture(furniture, rotation, effective_rect, unrotated_rect)
                self.furnitures.append(new_furniture)
                break

    def get_furniture_rects(self, furniture, rotation):
        size = dropY(furniture.size)
        effective_rect = Rect(offset=ivec2(0,0), size=rotateSize2D(size,rotation))
        unrotated_rect = Rect(offset=ivec2(0,0), size=size)
        return effective_rect, unrotated_rect


    def collides(self, rect: Rect) -> bool:
        for furniture in self.furnitures:
            if furniture.effective_rect.collides(rect):
                return True
        return False


    def get_random_pos(self, rect: Rect) -> ivec2:
        # Determine if rect fits in area
        max_loc = self.area.toRect().size - rect.size + ivec2(1,1) # +1,1 because np.random is exclusive
        if (max_loc.x <= 0 or max_loc.y <= 0):
            return None
        # if it fits, return valid random location
        x = np.random.randint(max_loc.x)
        y = np.random.randint(max_loc.y)
        return ivec2(x,y)


    def build(self, itf: Interface, area: Area):
        itf.transform.push(Transform(area.offset))
        for furniture in self.furnitures:
            if not furniture.is_dummy:
                t = rotatedAreaTransform2(furniture.unrotated_rect.toArea(), furniture.rotation)
                itf.transform.push(t)
                furniture.object.build(itf)
                itf.transform.pop(t)
        itf.transform.pop(Transform(area.offset))
