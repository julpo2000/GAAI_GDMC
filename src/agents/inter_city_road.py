import math
from copy import copy, deepcopy
from itertools import combinations
from typing import List

from agents.a_star import AStarRoadPath
from agents.plot import Road
from agents.road_util import generate_road_pieces_from_path
from agents.world import World
from gdpc.vector_tools import Rect, l1Distance
from mc.legacy_functions import set_rect
from mc.worldData import WorldData
import numpy as np


def inter_city_road(worlds: List[World], world_rect: Rect):
    print("Collecting total WorldData to generate inter-city roads")
    world_data = WorldData(build_rect=world_rect, debug_plot=False)

    print("Ignore this city color: :p")
    world = combine_worlds(worlds, world_data)

    roads_to_lay = find_roads_to_connect_between_towns(worlds, world.build_rect.offset)

    unbuildable_map = copy(world.plot_map.map)
    unbuildable_map += world.road_map.map + world.world_data.structure_map + world.wall_map.map +\
                       world.farm_map.map + world.water_plot_map.map + \
                       world.walled_in_map.map

    avoid_if_possible_map = world.world_data.structure_map + 5*world.wall_map.map + 2*world.plot_map.map +\
                       world.farm_map.map + world.water_plot_map.map

    for point1, point2 in roads_to_lay:
        road = build_road_between_points(world, point1, point2, soft_avoid_map=avoid_if_possible_map*5)

        if type(road) == Road:
            print("Inter-city road successful")
            world.roads += [road]
            for piece in road.road_pieces:
                new_pixels = []
                for pixel in list(piece.pixels):
                    if unbuildable_map[pixel.x, pixel.y] == 0:
                        new_pixels.append(pixel)
                if len(new_pixels) == 0:
                    new_pixels.append(piece.nodes[0])
                    new_pixels.append(piece.nodes[1])
                piece.pixels = tuple(new_pixels)

        else:
            print("Inter-city road unsuccessful")

    tree_removal_mask = np.ones_like(unbuildable_map)
    for subworld in worlds:
        rect = deepcopy(subworld.build_rect)
        rect.offset -= deepcopy(world.build_rect.offset)
        set_rect(tree_removal_mask, rect, 0)

    return world, world_data, tree_removal_mask


def combine_worlds(worlds: List[World], world_data):
    """ currently only combines maps since these are needed for special road agent"""
    combined_world = World(build_rect=world_data.build_rect, world_data=world_data)

    for world in worlds:
        offset = world.build_rect.offset - combined_world.build_rect.offset

        combined_world.plot_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.plot_map.map
        combined_world.road_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.road_map.map
        combined_world.farm_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.farm_map.map
        combined_world.expanded_plot_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.expanded_plot_map.map
        combined_world.water_plot_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.water_plot_map.map
        combined_world.wall_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.wall_map.map
        combined_world.walled_in_map.map[offset.x:offset.x + world.build_rect.size.x, offset.y:offset.y + world.build_rect.size.y] += world.walled_in_map.map
    return combined_world


def find_roads_to_connect_between_towns(worlds: List[World], build_rect_offset):
    possible_nodes = []
    for city in worlds:
        road_nodes = []
        for road in city.roads:
            for piece in road.road_pieces:
                # we only accept road nodes that are not walled in
                if city.walled_in_map.get(piece.nodes[0]) == 0:
                    road_nodes.append(piece.nodes[0] + city.build_rect.offset - build_rect_offset)
                if city.walled_in_map.get(piece.nodes[1]) == 0:
                    road_nodes.append(piece.nodes[1] + city.build_rect.offset - build_rect_offset)

        if len(road_nodes) == 0:
            continue
        road_nodes = list(set(road_nodes))
        possible_nodes.append(road_nodes)

    roads_to_connect = []
    for node_lists in combinations(possible_nodes, 2):  # 2 for pairs, 3 for triplets, etc
        city1_nodes = node_lists[0]
        city2_nodes = node_lists[1]

        shortest_dist = math.inf
        shortest_nodes = None

        for node1 in city1_nodes:
            for node2 in city2_nodes:
                dist = l1Distance(node1, node2)
                if dist < shortest_dist:
                    shortest_dist = dist
                    shortest_nodes = (node1, node2)

        if shortest_dist < math.inf:
            roads_to_connect.append(shortest_nodes)

    return roads_to_connect


def build_road_between_points(world, point1, point2, width=3, average_road_length=15, soft_avoid_map=None, avoid_plots=False):

    AStarAgent = AStarRoadPath(road_map=world.road_map.map, building_map=world.plot_map.map,
                               world_data=world.world_data,
                               start=point1, goal=point2, width=width,
                               avoid_roads=False, avoid_plots=avoid_plots, diagonal=True,
                               soft_avoid_map=soft_avoid_map)
    path = AStarAgent.get_path()

    if path is None:
        print("no A* path found")
        return False

    road_pieces, all_pixels = generate_road_pieces_from_path(path, width,
                                                             start_from_head=True,
                                                             world_data=world.world_data,
                                                             average_road_length=average_road_length)

    world.process_new_road_pixels(all_pixels)
    return Road(id=len(world.roads) + 1, width=width, road_pieces=road_pieces)

