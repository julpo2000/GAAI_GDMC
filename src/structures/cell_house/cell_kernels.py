import copy
from enum import Enum, IntEnum
import random
from tkinter.tix import CELL
from typing import List
from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect

class Cell(IntEnum):
    AIR = 0
    WALL = 1
    INNER = 2
    HAS_LOWER_FLOOR = 3
    GLASS = 4
    DOOR = 5
    ROOF_SLAB_BOTTOM = 6
    ROOF_SLAB_TOP = 7
    NO_LOWER_FLOOR = 8
    ALL = 9
    ROOF_PLANKS = 10
    ROOF_OR_AIR_OR_WOOL = 11
    PILLAR = 12
    WALL_OR_GLASS_OR_DOOR_OR_PILLAR = 13
    WOOL = 14
    WOOL_ROOF = 15
    WOOL_PILLAR = 16
    AIR_OR_WOOL_ROOF = 17


class CellKernel:
    kernel: np.ndarray
    rect: Rect = Rect(size=ivec2(3,3))
    placement: int
    places_once: bool = True

    def rotate(self, rotation):
        rotated = copy.deepcopy(self.kernel)
        rotated = np.rot90(rotated, k=rotation)
        return rotated

    def get(self, point: ivec2, map: np.ndarray = None):
        if map is None:
            map = self.kernel
        return map[point.x,point.y]

    # TODO: This function takes a lot of time according to profiling. It is a prime candidate for optimization.
    def is_match(self, neighbors: np.ndarray):
        for i in range(4):
            rotated = self.rotate(i)
            if self.is_rotated_match(rotated,neighbors):
                return True
        return False

    def is_rotated_match(self, kernel: np.ndarray, neighbors: np.ndarray):
        for point in self.rect.inner:
            m = self.get(point, kernel)
            n = self.get(point, neighbors)
            if m == Cell.ALL:
                continue
            if m == Cell.INNER:
                if not(n == m or n == 1):
                    return False
            elif m == Cell.AIR:
                if not(n == m or n == Cell.HAS_LOWER_FLOOR):
                    return False
            elif m == Cell.ROOF_OR_AIR_OR_WOOL:
                if not(n == Cell.ROOF_PLANKS or n == Cell.ROOF_SLAB_BOTTOM or n == Cell.ROOF_SLAB_TOP or n == Cell.AIR or n == Cell.WOOL or n == Cell.WOOL_ROOF):
                    return False
            elif m == Cell.WALL_OR_GLASS_OR_DOOR_OR_PILLAR:
                if not(n == Cell.WALL or n == Cell.GLASS or n == Cell.DOOR or n == Cell.PILLAR or n == Cell.WOOL):
                    return False
            elif m == Cell.AIR_OR_WOOL_ROOF:
                if not(n == Cell.AIR or n == Cell.WOOL_ROOF):
                    return False
            else:
                if n != m:
                    return False
        return True

    def step(self, neighbors: np.ndarray):
        if self.is_match(neighbors):
            return self.placement
        return None

class MazeCarver1(CellKernel):
    kernel: np.ndarray = np.array([
        [9,1,9],
        [0,0,0],
        [9,0,9],
    ])
    placement: int = 4
    places_once: bool = True

class MazeCarver2(CellKernel):
    kernel: np.ndarray = np.array([
        [0,4,0],
        [0,0,0],
        [9,9,9],
    ])
    placement: int = 1
    places_once: bool = False

class MazeEntry(CellKernel):
    kernel: np.ndarray = np.array([
        [9,1,9],
        [0,0,0],
        [0,0,0],
    ])
    placement: int = 1
    places_once: bool = True

class ShapeExtender(CellKernel):
    kernel: np.ndarray = np.array([
        [9,1,9],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(Cell.WALL)
    places_once: bool = True


class ShapeSquarer(CellKernel):
    kernel: np.ndarray = np.array([
        [1,1,9],
        [1,0,9],
        [9,9,9],
    ])
    placement: int = int(Cell.WALL)
    places_once: bool = True


class ShapeFiller(CellKernel):
    kernel: np.ndarray = np.array([
        [9,1,9],
        [1,0,1],
        [9,1,9],
    ])
    placement: int = int(Cell.WALL)
    places_once: bool = False


class CornerPillarer(CellKernel):
    kernel: np.ndarray = np.array([
        [9,13,11],
        [13,1,11],
        [11,11,11],
    ])
    placement: int = int(Cell.PILLAR)
    places_once: bool = False

class WoolPillarer(CellKernel):
    kernel: np.ndarray = np.array([
        [14,14,0],
        [14,14,0],
        [0,0,0],
    ])
    placement: int = int(Cell.WOOL_PILLAR)
    places_once: bool = False

class WallPillarer(CellKernel):
    kernel: np.ndarray = np.array([
        [11,11,11],
        [13,1,13],
        [9,9,9],
    ])
    placement: int = int(Cell.PILLAR)
    places_once: bool = False


class ShapeProtruder(CellKernel):
    kernel: np.ndarray = np.array([
        [1,1,1],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(Cell.WALL)
    places_once: bool = True

class WoolProtruder(CellKernel):
    kernel: np.ndarray = np.array([
        [9,1,9],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(Cell.WOOL)
    places_once: bool = True


class ShapeEroder(CellKernel):
    kernel: np.ndarray = np.array([
        [1,9,0],
        [9,1,0],
        [0,0,0],
    ])
    placement: int = int(Cell.AIR)
    places_once: bool = True


class Waller(CellKernel):
    kernel: np.ndarray = np.array([
        [2,2,2],
        [2,1,2],
        [2,2,2],
    ])
    placement: int = int(Cell.INNER)
    places_once: bool = False


class WindowStarter(CellKernel):
    kernel: np.ndarray = np.array([
        [11,11,11],
        [1,1,1],
        [11,11,11],
    ])
    placement: int = int(Cell.GLASS)
    places_once: bool = True


class WindowExtender(CellKernel):
    kernel: np.ndarray = np.array([
        [11,11,9],
        [4,1,1],
        [11,11,9],
    ])
    placement: int = int(Cell.GLASS)
    places_once: bool = True


class WindowBreaker(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [4,4,4],
        [9,9,9],
    ])
    placement: int = int(Cell.WALL)
    places_once: bool = True


class WindowMerger(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [4,1,4],
        [9,9,9],
    ])
    placement: int = int(Cell.GLASS)
    places_once: bool = True


class DoorPlacer(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [1,1,1],
        [9,9,9],
    ])
    placement: int = int(Cell.DOOR)
    places_once: bool = True


class BottomSlabber(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [9,10,17],
        [9,9,9],
    ])
    placement: int = int(Cell.ROOF_SLAB_BOTTOM)
    places_once: bool = False


class TopSlabber(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [6,17,9],
        [9,9,9],
    ])
    placement: int = int(Cell.ROOF_SLAB_TOP)
    places_once: bool = False


class RoofPlanker(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [9,3,9],
        [9,9,9],
    ])
    placement: int = int(Cell.ROOF_PLANKS)
    places_once: bool = False


class RoofRemover(CellKernel):
    kernel: np.ndarray = np.array([
        [9,9,9],
        [9,11,9],
        [9,9,9],
    ])
    placement: int = int(Cell.AIR)
    places_once: bool = False
