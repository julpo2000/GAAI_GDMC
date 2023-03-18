import math
import random
import time
from copy import copy
from dataclasses import dataclass, field
from enum import IntEnum
from operator import itemgetter
from typing import Dict, List, Union
from glm import ivec2, ivec3
import numpy as np
from scipy import ndimage
from scipy.ndimage import label

from agents.plot import Plot
from gdpc.model import Model
from gdpc.vector_tools import Rect, addY, distance, l1Distance
from mc.legacy_functions import get_ivec2_neighbors
import matplotlib.pyplot as plt
from skimage.segmentation import flood_fill

from agents.a_star import AStarNumpyArray


class RoomType(IntEnum):
    CORRIDOR = 0,
    MISC = 1,
    BEDROOM = 2,
    WORKROOM = 3,
    TINY_ROOM = 4,
    KITCHEN = 5,


CORRIDOR_INDICATOR = 2


@dataclass
class Room:
    type: RoomType
    cells: List[ivec2]
    door_locations: List[tuple] = field(default_factory=list)


def seperate_floor_into_rooms(floor_layout) -> List[Room]:
    simple_floor_layout = np.clip(copy(floor_layout), 0, 1)
    feature_array, num_rooms = label(simple_floor_layout)
    rooms = []

    for i in range(1, num_rooms + 1):
        map = (feature_array == i).astype(int) * floor_layout

        corridor = make_corridor(map)
        if corridor is None:
            return []
        rooms.append(corridor)

    for room in rooms:
        for cell in room.cells:
            floor_layout[cell.x, cell.y] = CORRIDOR_INDICATOR

    simple_floor_layout = copy(floor_layout)
    simple_floor_layout = (simple_floor_layout == 1).astype(int)
    feature_array, num_rooms = label(simple_floor_layout)

    for i in range(1, num_rooms + 1):
        map = (feature_array == i).astype(int) * np.ones_like(feature_array)
        indexs = np.argwhere(map)
        cells = [ivec2(point[0], point[1]) for point in indexs]
        room_size = len(cells)
        amount_of_door_wanted = room_size // 5 + 1
        doors = []

        # place door(s) in room
        for cell in cells:
            if len(doors) >= amount_of_door_wanted:
                break
            neighbors = get_ivec2_neighbors(cell)

            # reject door location if there is already a door nearby
            if len(doors) > 0 and min([l1Distance(cell, door_loc[0]) for door_loc in doors]) <= 3:
                continue

            for i, point in enumerate(neighbors):
                # we only make doors to corridors
                if floor_layout[point.x, point.y] == CORRIDOR_INDICATOR:
                    doors.append((cell, i))

                    # also make sure the corridor knows about the door
                    for room in rooms:
                        if point in room.cells:
                            room.door_locations.append((point, (i + 2) % 4))
                    break
        rooms.append(Room(RoomType.MISC, cells=cells, door_locations=doors))

    return rooms


def make_corridor(floor_layout):
    arr = np.where(floor_layout == 2)
    points_of_interest = []
    for i in range(len(arr[0])):
        points_of_interest.append(ivec2(arr[0][i], arr[1][i]))

    if len(points_of_interest) == 0:
        return None

    cells = []

    if len(points_of_interest) == 2:
        a_star = AStarNumpyArray(floor_layout, start=points_of_interest[0], goal=points_of_interest[1])
        path = a_star.get_path()
        cells = path

    if len(points_of_interest) == 1:
        cells = points_of_interest

    if len(points_of_interest) > 2:
        arr = np.where(floor_layout > 0)
        for i in range(len(arr[0])):
            cells.append(ivec2(arr[0][i], arr[1][i]))

    indexes = np.argwhere(floor_layout)
    while len(cells) / len(indexes) < 0.25:
        positions = [ivec2(point[0], point[1]) for point in indexes]
        furthest_point = None
        longest_dist = -math.inf
        for point in positions:
            dist = min([distance(point, point2) for point2 in cells])
            if dist > longest_dist:
                longest_dist = dist
                furthest_point = point

        random_point = random.choice(cells)
        a_star = AStarNumpyArray(floor_layout, start=random_point, goal=furthest_point)
        path = a_star.get_path()

        cells = list(set(cells + path))

    return Room(RoomType.CORRIDOR, cells=cells)







