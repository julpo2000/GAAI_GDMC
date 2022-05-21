import math
from copy import deepcopy
from dataclasses import dataclass, field
from typing import List

from glm import ivec2, vec2, ivec3
import numpy as np
from scipy import ndimage

from agents.plot import RoadPiece, Road
from agents.road_extender_agent import RoadExtenderAgent
from agents.road_util import find_closest_road_node, generate_road_pieces_from_path
from mc.block import Block
from mc.geometry import placeList
from mc.interface import Interface
from mc.vectorUtil import point_dist_to_non_zero, line_to_pixels, Transform, addY, Area, l1Distance
from mc.worldData import WorldData
from util.range import Range
from util.util import eprint
from .road_agent import RoadAgent

import matplotlib.pyplot as plt
from util.a_star import AStarRoadPath, AStarRoadPathAdvanced
from .wall_agent import WALL_STEP


class RoadSpecialAgent(RoadAgent):
    def __init__(self, world, extension_range: Range, max_exploration_distance=200, min_exploration_distance=50, minimum_eval=0):
        super().__init__(world)
        self.max_exploration_distance = max_exploration_distance
        self.min_exploration_distance = min_exploration_distance
        self.minimum_eval = minimum_eval
        self.extension_range = extension_range

    def step(self, n):
        if n % 5 != 0 or n < WALL_STEP + 1:
            return

        size = 20
        cool_spots = self.world.world_data.get_good_build_locations(size=size, step_resolution=10, margin=5, top_n=200)

        for spot in cool_spots:
            location = spot[0]
            if spot[1] / size**2 < -0.03:  # minumum eval the spot should have to be worth expending to
                continue

            if (location.x, location.y) in [tuple(coord) for coord in np.argwhere(self.world.plot_map.map).tolist()]:
                continue
            closest_road, closest_node, closest_distance, is_head_node, is_new_road = find_closest_road_node(self.world, location)
            # print("leggo A star to:", location + self.world.build_rect.offset, " with eval: ", spot[1] / size**2, " distance: ", closest_distance)

            if self.max_exploration_distance > closest_distance > self.min_exploration_distance:
                AStarAgent = AStarRoadPath(road_map=self.world.road_map.map, building_map=self.world.plot_map.map,
                                           world_data=self.world.world_data,
                                           start=closest_node, goal=location, width=closest_road.width,
                                           avoid_roads=False, avoid_plots=False, diagonal=True)
                path = AStarAgent.get_path()

                if path is None:
                    print("no A* path found")
                    continue

                road_pieces, all_pixels = generate_road_pieces_from_path(path, closest_road.width,
                                                                         start_from_head=is_head_node,
                                                                         world_data=self.world.world_data)

                if not self.collides(all_pixels, bulldoze=True):
                    self.world.process_new_road_pixels(all_pixels)
                    # print("made road from", closest_node + self.world.build_rect.offset, " to: ", location + self.world.build_rect.offset)

                    if is_new_road:
                        road = Road(id=len(self.world.roads) + 1, width=closest_road.width, road_pieces=road_pieces)
                        new_agent = RoadExtenderAgent(self.world, extension_range=self.extension_range,
                                                      nodes=None, pixels=all_pixels,
                                                      road_width=closest_road.width, minimum_eval=self.minimum_eval,
                                                      road=road)
                        self.world.road_agents.append(new_agent)
                    else:
                        if is_head_node:
                            for piece in road_pieces:
                                closest_road.road_pieces.append(piece)
                        else:
                            for piece in road_pieces:
                                closest_road.road_pieces.insert(0, piece)
                else:
                    continue
                return

