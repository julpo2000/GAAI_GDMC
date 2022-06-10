import copy
from enum import Enum, IntEnum
import random
from typing import List
from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect

class MarkovSymbol(IntEnum):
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


class MarkovRule:
    rule: np.ndarray
    rect: Rect = Rect(size=ivec2(3,3))
    placement: int
    places_once: bool = True

    def rotate(self, rotation):
        rotated = copy.deepcopy(self.rule)
        rotated = np.rot90(rotated, k=rotation)
        return rotated

    def get(self, point: ivec2, map: np.ndarray = None):
        if map is None:
            map = self.rule
        return map[point.x,point.y]

    # TODO: This function takes a lot of time according to profiling. It is a prime candidate for optimization.
    def is_match(self, neighbors: np.ndarray):
        for i in range(4):
            rotated = self.rotate(i)
            if self.is_rotated_match(rotated,neighbors):
                return True
        return False

    def is_rotated_match(self, rule: np.ndarray, neighbors: np.ndarray):
        for point in self.rect.inner:
            m = self.get(point, rule)
            n = self.get(point, neighbors)
            if m == MarkovSymbol.ALL:
                continue
            if m == MarkovSymbol.INNER:
                if not(n == m or n == 1):
                    return False
            elif m == MarkovSymbol.AIR:
                if not(n == m or n == MarkovSymbol.HAS_LOWER_FLOOR):
                    return False
            elif m == MarkovSymbol.ROOF_OR_AIR_OR_WOOL:
                if not(n == MarkovSymbol.ROOF_PLANKS or n == MarkovSymbol.ROOF_SLAB_BOTTOM or n == MarkovSymbol.ROOF_SLAB_TOP or n == MarkovSymbol.AIR or n == MarkovSymbol.WOOL or n == MarkovSymbol.WOOL_ROOF):
                    return False
            elif m == MarkovSymbol.WALL_OR_GLASS_OR_DOOR_OR_PILLAR:
                if not(n == MarkovSymbol.WALL or n == MarkovSymbol.GLASS or n == MarkovSymbol.DOOR or n == MarkovSymbol.PILLAR or n == MarkovSymbol.WOOL):
                    return False
            elif m == MarkovSymbol.AIR_OR_WOOL_ROOF:
                if not(n == MarkovSymbol.AIR or n == MarkovSymbol.WOOL_ROOF):
                    return False
            else:
                if n != m:
                    return False
        return True

    def step(self, neighbors: np.ndarray):
        if self.is_match(neighbors):
            return self.placement
        return None

class MazeCarver1(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [0,0,0],
        [9,0,9],
    ])
    placement: int = 4
    places_once: bool = True

class MazeCarver2(MarkovRule):
    rule: np.ndarray = np.array([
        [0,4,0],
        [0,0,0],
        [9,9,9],
    ])
    placement: int = 1
    places_once: bool = False

class MazeEntry(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [0,0,0],
        [0,0,0],
    ])
    placement: int = 1
    places_once: bool = True

class ShapeExtender(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.WALL)
    places_once: bool = True


class ShapeSquarer(MarkovRule):
    rule: np.ndarray = np.array([
        [1,1,9],
        [1,0,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.WALL)
    places_once: bool = True


class ShapeFiller(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [1,0,1],
        [9,1,9],
    ])
    placement: int = int(MarkovSymbol.WALL)
    places_once: bool = False


class CornerPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [9,13,11],
        [13,1,11],
        [11,11,11],
    ])
    placement: int = int(MarkovSymbol.PILLAR)
    places_once: bool = False

class WoolPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [14,14,0],
        [14,14,0],
        [0,0,0],
    ])
    placement: int = int(MarkovSymbol.WOOL_PILLAR)
    places_once: bool = False

class WallPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,11],
        [13,1,13],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.PILLAR)
    places_once: bool = False


class ShapeProtruder(MarkovRule):
    rule: np.ndarray = np.array([
        [1,1,1],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.WALL)
    places_once: bool = True

class WoolProtruder(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.WOOL)
    places_once: bool = True


class ShapeEroder(MarkovRule):
    rule: np.ndarray = np.array([
        [1,9,0],
        [9,1,0],
        [0,0,0],
    ])
    placement: int = int(MarkovSymbol.AIR)
    places_once: bool = True


class Waller(MarkovRule):
    rule: np.ndarray = np.array([
        [2,2,2],
        [2,1,2],
        [2,2,2],
    ])
    placement: int = int(MarkovSymbol.INNER)
    places_once: bool = False


class WindowStarter(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,11],
        [1,1,1],
        [11,11,11],
    ])
    placement: int = int(MarkovSymbol.GLASS)
    places_once: bool = True


class WindowExtender(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,9],
        [4,1,1],
        [11,11,9],
    ])
    placement: int = int(MarkovSymbol.GLASS)
    places_once: bool = True


class WindowBreaker(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [4,4,4],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.WALL)
    places_once: bool = True


class WindowMerger(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [4,1,4],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.GLASS)
    places_once: bool = True


class DoorPlacer(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [1,1,1],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.DOOR)
    places_once: bool = True


class BottomSlabber(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,10,17],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.ROOF_SLAB_BOTTOM)
    places_once: bool = False


class TopSlabber(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [6,17,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.ROOF_SLAB_TOP)
    places_once: bool = False


class RoofPlanker(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,3,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.ROOF_PLANKS)
    places_once: bool = False


class RoofRemover(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,11,9],
        [9,9,9],
    ])
    placement: int = int(MarkovSymbol.AIR)
    places_once: bool = False
