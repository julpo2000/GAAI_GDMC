from copy import copy
from typing import List
from dataclasses import dataclass
import random
import numpy as np
from glm import ivec2
from scipy.ndimage import binary_dilation

from gdpc.editor import Editor
from gdpc.vector_tools import Box, Rect, dropY, rotateSize2D
from gdpc.transform import Transform, rotatedBoxTransform
from mc.legacy_functions import find_rectangles_in_array, set_rect

from structures.furniture.bed import Bed
from structures.furniture.clock import Clock
from structures.furniture.kitchen import Kitchen
from structures.furniture.metal_workshop import MetalWorkshop
from structures.furniture.piano import Piano
from structures.furniture.small_furnitures import HangingLantern, Lamp
from structures.furniture.table import Table
from structures.furniture.workbench import Workbench
from structures.furniture.shelf import Shelf


@dataclass
class Furniture:
    object: object
    rotation: int
    rect: Rect


class FurnitureGenerator:
    def __init__(self, area: Box, wood_type: str, all_furniture: List[object], placeable_area_array: np.array, low_roofed_map, walls):
        self.area = area
        self.all_furniture = all_furniture
        self.furnitures: List[Furniture] = []
        self.wood_type = wood_type
        self.placeable_area = placeable_area_array
        self.walls = walls
        self.placeable_low_roof_area = low_roofed_map * placeable_area_array
        self.hang_lights()
        self.model_interior(self.all_furniture)

    def model_interior(self, all_furniture: List[object]) -> None:
        for i in range(50):
            for furniture in all_furniture:
                rotations = [0, 1, 2, 3]
                random.shuffle(rotations)
                for rotation in rotations:
                    effective_size = rotateSize2D(dropY(furniture.size), rotation)

                    against_wall_area = binary_dilation(self.walls, iterations=min(furniture.size)) * self.placeable_area
                    possible_wall_rects = find_rectangles_in_array(against_wall_area, exact_size=effective_size)

                    possible_rects = find_rectangles_in_array(self.placeable_area, exact_size=effective_size)

                    if len(possible_rects) < 1:
                        continue

                    if len(possible_wall_rects) > 0:
                        rect = random.choice(possible_wall_rects)
                    else:
                        rect = random.choice(possible_rects)

                    self.furnitures.append(Furniture(furniture, rotation, rect))
                    set_rect(self.placeable_area, rect.dilated(dilation=2), value=0)
                    break

    def hang_lights(self):
        lanterns = [HangingLantern()]
        light_map = copy(self.placeable_low_roof_area)
        for i in range(50):
            for furniture in lanterns:
                rotation = random.randint(0, 3)
                effective_size = rotateSize2D(dropY(furniture.size), rotation)
                possible_rects = find_rectangles_in_array(light_map, exact_size=effective_size)

                if len(possible_rects) < 1:
                    continue

                rect = random.choice(possible_rects)
                self.furnitures.append(Furniture(furniture, rotation, rect))
                set_rect(self.placeable_area, rect, value=0)
                set_rect(self.placeable_low_roof_area, rect, value=0)
                set_rect(light_map, Rect(offset=rect.offset - ivec2(3, 3), size=rect.size + ivec2(9, 9)), value=0)

        if len(self.furnitures) < 1:
            self.all_furniture.insert(0, Lamp(self.wood_type))

    def build(self, editor: Editor, area: Box = None):
        if area is None:
            area = self.area
        editor.transform.push(Transform(area.offset))
        for furniture in self.furnitures:
            t = rotatedBoxTransform(furniture.rect.toBox(), furniture.rotation)
            editor.transform.push(t)
            furniture.object.build(editor)
            editor.transform.pop(t)
        editor.transform.pop(Transform(area.offset))
