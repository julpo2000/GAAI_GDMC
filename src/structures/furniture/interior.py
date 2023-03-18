from typing import List
from dataclasses import dataclass
import random
import numpy as np
from glm import ivec2
from gdpc.block import Block
from gdpc.geometry import placeRect

from gdpc.editor import Editor
from gdpc.vector_tools import Box, Rect, dropY, rotateSize2D
from gdpc.transform import Transform, rotatedBoxTransform
from structures.furniture.bed import Bed
from structures.furniture.clock import Clock
from structures.furniture.kitchen import Kitchen
from structures.furniture.metal_workshop import MetalWorkshop
from structures.furniture.piano import Piano
from structures.furniture.table import Table
from structures.furniture.workbench import Workbench
from structures.furniture.shelf import Shelf


@dataclass
class Furniture:
    object: object = None
    rotation: int = 0
    effective_rect: Rect = None
    is_dummy: bool = False


class Interior:
    def __init__(self, area: Box, wood_type: str = "spruce", used_furniture: List[object] = None, dummy_furniture: List[Rect] = None):
        self.area = area
        self.wood_type = wood_type
        if used_furniture is None:
            used_furniture = self.select_furniture()
        self.furnitures: List[Furniture] = []
        # add pre-existing objects
        if dummy_furniture:
            for dummy in dummy_furniture:
                self.furnitures.append(Furniture(effective_rect=dummy, is_dummy=True))
        self.model_interior(used_furniture) # No building, just filling objects[]


    def select_furniture(self):
        all_furniture = [Table(self.wood_type), Kitchen(), MetalWorkshop(), Clock(self.wood_type),
            Workbench(self.wood_type), Shelf(self.wood_type), Piano(self.wood_type), Bed()]

        all_furniture = [furniture for furniture in all_furniture if furniture.size.y <= self.area.size.y]
        n_furniture_types = 1 + int(self.area.toRect().area/16)
        should_replace = n_furniture_types > len(all_furniture)
        used_furniture = np.random.choice(all_furniture, n_furniture_types, should_replace)
        return used_furniture


    def model_interior(self, used_furniture: List[object]) -> None:
        # 200 attempts to place objects.
        for _ in range(200):
            furniture = random.choice(used_furniture)
            rotation = random.randint(0,3)
            effective_size = rotateSize2D(dropY(furniture.size), rotation)
            pos = self.get_random_pos(effective_size)
            if pos is None:
                continue
            effective_rect = Rect(pos, effective_size)
            if self.collides(effective_rect):
                continue
            new_furniture = Furniture(furniture, rotation, effective_rect)
            self.furnitures.append(new_furniture)


    def collides(self, rect: Rect) -> bool:
        for furniture in self.furnitures:
            if furniture.effective_rect.collides(rect):
                return True
        return False


    def get_random_pos(self, size: ivec2) -> ivec2:
        # Determine if rect fits in area
        max_loc = self.area.toRect().size - size + 1 # +1 because np.random is exclusive
        if (max_loc.x <= 0 or max_loc.y <= 0):
            return None
        # if it fits, return valid random location
        x = np.random.randint(max_loc.x)
        y = np.random.randint(max_loc.y)
        return ivec2(x,y)


    def build(self, editor: Editor, area: Box = None):
        if area is None:
            area = self.area
        editor.transform.push(Transform(area.offset))
        for furniture in self.furnitures:
            if not furniture.is_dummy:
                t = rotatedBoxTransform(furniture.effective_rect.toBox(), furniture.rotation)
                editor.transform.push(t)
                furniture.object.build(editor)
                editor.transform.pop(t)
            # else:
            #     placeRect(editor, furniture.effective_rect, 0, Block("red_wool"))
        editor.transform.pop(Transform(area.offset))
