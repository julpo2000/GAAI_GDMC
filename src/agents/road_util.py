import math
from copy import deepcopy
from dataclasses import dataclass, field
from typing import List
from glm import ivec2
from agents.plot import RoadPiece
from agents.world import World
from mc.vectorUtil import line_to_pixels, l1Distance
from mc.worldData import WorldData
from util.range import Range


@dataclass
class Path:
    path: List[ivec2] = field(default_factory=list)
    is_bridge: bool = False


def generate_road_pieces_from_path(total_path, width, start_from_head, world_data: WorldData):
    paths = []
    road_pieces = []
    all_pixels = []

    average_road_length = 8
    min_bridge_length = 3
    bridge_margin = 2

    bridges = detect_bridges(total_path, world_data, min_bridge_length)

    # splitting path into Path() objects at bridge positions
    previous_stop = 0
    for bridge in bridges:
        if bridge[0] - previous_stop - bridge_margin > 1:
            print("test: ", total_path[previous_stop:bridge[0] + 1 - bridge_margin])
            paths.append(Path(total_path[previous_stop:bridge[0] + 1 - bridge_margin], is_bridge=False))

        start = bridge[0] - bridge_margin if bridge[0] - bridge_margin > 2 else 0
        end = bridge[1] + 1 + bridge_margin if bridge[1] + 1 + bridge_margin < len(total_path) else len(total_path) - 1

        paths.append(Path(total_path[start:end + 1], is_bridge=True))
        previous_stop = end

    if len(total_path) - previous_stop > 1:
        paths.append(Path(total_path[previous_stop:], is_bridge=False))

    # splitting longer paths into smaller pieces
    paths2 = []
    for path in paths:
        print("2332 path.path: ", path.path, " bridge: ", path.is_bridge)

        if path.is_bridge:
            paths2.append(path)
        else:
            path_sizes = split_path(len(path.path), average_road_length)
            print("path sizes: ", path_sizes)
            previous_stop = 0
            for size in path_sizes:
                print("path: ", path.path[previous_stop:previous_stop + size + 1])
                paths2.append(Path(path.path[previous_stop:previous_stop + size + 1], is_bridge=False))
                previous_stop = previous_stop + size

    # generating roadpieces from the Path objects
    for path in paths2:
        print("path.path: ", path.path, " bridge: ", path.is_bridge)
        node1 = path.path[0]
        node2 = path.path[-1]
        pixels = tuple(line_to_pixels(Range(node1, node2), width=width))

        if start_from_head:
            road_pieces.append(
                RoadPiece(nodes=(node1, node2), pixels=pixels, is_special_road=True, center_pixels=tuple(path.path),
                          is_bridge=path.is_bridge))
        else:
            road_pieces.append(
                RoadPiece(nodes=(node2, node1), pixels=pixels, is_special_road=True, center_pixels=tuple(path.path),
                          is_bridge=path.is_bridge))

        all_pixels += list(pixels)

    return road_pieces, all_pixels


def detect_bridges(total_path, world_data, min_bridge_length):
    bridges = []

    current_water_path = []
    for i, px in enumerate(total_path):
        if world_data.water_map[px.x, px.y] > 0:
            current_water_path.append(i)
        else:
            if len(current_water_path) > min_bridge_length:
                bridges.append([current_water_path[0], current_water_path[-1]])
                current_water_path = []

    if len(current_water_path) > min_bridge_length:
        bridges.append([current_water_path[0], current_water_path[-1]])

    return bridges


def split_path(path_length, average_road_length):
    n = math.ceil(path_length / average_road_length)

    if path_length % n == 0:
        return [path_length // n]*n
    else:

        zp = n - (path_length % n)
        pp = path_length // n
        result = []
        for i in range(n):
            if i >= zp:
                result.append(pp + 1)
            else:
                result.append(pp)
        return result


def find_closest_road_node(world: World, point: ivec2):
    closest_distance = math.inf
    closest_node = None
    closest_road = None
    is_head_node = True
    is_new_road = True

    for road in world.roads:
        for node in road.get_all_nodes():
            distance = l1Distance(point, node)
            if distance < closest_distance:
                closest_distance = distance
                closest_node = deepcopy(node)
                closest_road = road
                if node in [road.get_head_node(), road.get_tail_node()]:
                    is_new_road = False
                    if node == road.get_tail_node():
                        is_head_node = False
                    else:
                        is_head_node = True
                else:
                    is_new_road = True
                    is_head_node = True

    # damn look at that sick amount of return values very pogchamp
    return closest_road, closest_node, closest_distance, is_head_node, is_new_road



