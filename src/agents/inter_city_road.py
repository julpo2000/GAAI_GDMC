from copy import copy, deepcopy
from itertools import combinations
from typing import List

from agents.plot import Road
from agents.road_special_agent import RoadSpecialAgent
from agents.road_util import find_closest_road_node
from agents.world import World
from mc.vectorUtil import Rect
from mc.worldData import WorldData
from util.range import Range
import matplotlib.pyplot as plt


def inter_city_road(worlds: List[World], world_rect: Rect):
    print("Collecting total WorldData to generate inter-city roads")
    world_data = WorldData(build_rect=world_rect, debug_plot=False)

    print("Fake city color: :p ")
    world = combine_worlds(worlds, world_data)
    road_agent = RoadSpecialAgent(world, 0, extension_range=Range(0, 0))

    roads_to_lay = find_roads_to_connect_between_towns(worlds)

    unbuildable_map = copy(world.plot_map.map)
    unbuildable_map += world.road_map.map + world.world_data.structure_map + world.wall_map.map +\
                       world.farm_map.map + world.expanded_plot_map.map + world.water_plot_map.map

    avoid_if_possible_map = world.world_data.structure_map + world.wall_map.map + 2*world.plot_map.map +\
                       world.farm_map.map + world.expanded_plot_map.map + world.water_plot_map.map

    for world1, world2, location, closest_road, closest_node, is_head_node, is_new_road in roads_to_lay:
        closest_road.width = 3
        location += world1.build_rect.offset - world.build_rect.offset
        closest_node += world2.build_rect.offset - world.build_rect.offset

        road = RoadSpecialAgent.extend_road_to_location(road_agent, location, closest_road, closest_node, is_head_node,
                                                 is_new_road, bulldoze=True, inter_city_road=True,
                                                        average_road_length=15, soft_avoid_map=avoid_if_possible_map*5)

        if type(road) == Road:
            print("ROAD IS OF MADE OF ROAD :)")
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
            print("ROAD IS NOT MADE OF ROAD :(")

    return world, world_data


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


def find_roads_to_connect_between_towns(worlds: List[World]):
    roads_to_connect = []
    for cities in combinations(worlds, 2):  # 2 for pairs, 3 for triplets, etc
        world1 = cities[0]
        world2 = cities[1]

        offset = world1.build_rect.offset - world2.build_rect.offset
        closest_road, closest_node, closest_distance, is_head_node, is_new_road = find_closest_road_node(world2, offset)

        offset = world2.build_rect.offset - world1.build_rect.offset
        closest_road2, closest_node2, closest_distance2, is_head_node2, is_new_road2 = find_closest_road_node(world1, offset)
        roads_to_connect.append((world1, world2, closest_node2, closest_road, closest_node, is_head_node, is_new_road))

    return roads_to_connect


