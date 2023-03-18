# from enum import IntEnum
from glm import ivec2
import numpy as np
from gdpc.vector_tools import Rect


# class MarkovSymbol(IntEnum):
#     AIR = 0
#     WALL = 1
#     INNER = 2
#     HAS_LOWER_FLOOR = 3
#     GLASS = 4
#     DOOR = 5
#     ROOF_SLAB_BOTTOM = 6
#     ROOF_SLAB_TOP = 7
#     NO_LOWER_FLOOR = 8
#     ALL = 9
#     ROOF_PLANKS = 10
#     ROOF_OR_AIR_OR_WOOL = 11
#     PILLAR = 12
#     WALL_OR_GLASS_OR_DOOR_OR_PILLAR = 13
#     WOOL = 14
#     WOOL_ROOF = 15
#     WOOL_PILLAR = 16
#     AIR_OR_WOOL_ROOF = 17


class MarkovRule:
    rule: np.ndarray
    rect: Rect = Rect(size=ivec2(3,3))
    placement: int
    places_once: bool = True

    def rotate(self, rotation):
        return np.rot90(self.rule, k=rotation)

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

            if m == 9:
                continue

            n = self.get(point, neighbors)

            if m == 0:
                if not(n == m or n == 3):
                    return False
            elif m == 2:
                if not(n == m or n == 1):
                    return False
            elif m == 11:
                if not(n == 10 or n == 6 or n == 7 or n == 0 or n == 14 or n == 15):
                    return False
            elif m == 13:
                if not(n == 1 or n == 4 or n == 5 or n == 12 or n == 14):
                    return False
            elif m == 17:
                if not(n == 0 or n == 15):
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
    placement: int = int(1)
    places_once: bool = True


class ShapeSquarer(MarkovRule):
    rule: np.ndarray = np.array([
        [1,1,9],
        [1,0,9],
        [9,9,9],
    ])
    placement: int = int(1)
    places_once: bool = True


class ShapeFiller(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [1,0,1],
        [9,1,9],
    ])
    placement: int = int(1)
    places_once: bool = False


class CornerPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [9,13,11],
        [13,1,11],
        [11,11,11],
    ])
    placement: int = int(12)
    places_once: bool = False

class WoolPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [14,14,0],
        [14,14,0],
        [0,0,0],
    ])
    placement: int = int(16)
    places_once: bool = False

class WallPillarer(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,11],
        [13,1,13],
        [9,9,9],
    ])
    placement: int = int(12)
    places_once: bool = False


class ShapeProtruder(MarkovRule):
    rule: np.ndarray = np.array([
        [1,1,1],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(1)
    places_once: bool = True

class WoolProtruder(MarkovRule):
    rule: np.ndarray = np.array([
        [9,1,9],
        [9,0,9],
        [9,9,9],
    ])
    placement: int = int(14)
    places_once: bool = True


class ShapeEroder(MarkovRule):
    rule: np.ndarray = np.array([
        [1,9,0],
        [9,1,0],
        [0,0,0],
    ])
    placement: int = int(0)
    places_once: bool = True


class Waller(MarkovRule):
    rule: np.ndarray = np.array([
        [2,2,2],
        [2,1,2],
        [2,2,2],
    ])
    placement: int = int(2)
    places_once: bool = False


class WindowStarter(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,11],
        [1,1,1],
        [11,11,11],
    ])
    placement: int = 4
    places_once: bool = True


class WindowExtender(MarkovRule):
    rule: np.ndarray = np.array([
        [11,11,9],
        [4,1,1],
        [11,11,9],
    ])
    placement: int = 4
    places_once: bool = False


class WindowBreaker(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [4,4,4],
        [9,9,9],
    ])
    placement: int = int(1)
    places_once: bool = True


class WindowMerger(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [4,1,4],
        [9,9,9],
    ])
    placement: int = 4
    places_once: bool = True


class DoorPlacer(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [1,1,1],
        [9,9,9],
    ])
    placement: int = int(5)
    places_once: bool = True


class BottomSlabber(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,10,17],
        [9,9,9],
    ])
    placement: int = int(6)
    places_once: bool = False


class TopSlabber(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [6,17,9],
        [9,9,9],
    ])
    placement: int = int(7)
    places_once: bool = False


class RoofPlanker(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,3,9],
        [9,9,9],
    ])
    placement: int = int(10)
    places_once: bool = False


class RoofRemover(MarkovRule):
    rule: np.ndarray = np.array([
        [9,9,9],
        [9,11,9],
        [9,9,9],
    ])
    placement: int = int(0)
    places_once: bool = False
