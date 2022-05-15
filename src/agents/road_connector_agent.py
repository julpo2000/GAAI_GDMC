import random
from typing import List
from glm import ivec2, vec2
import numpy as np

from agents.road_extender_agent import RoadExtenderAgent
from mc.vectorUtil import line_to_pixels, length2

from util.polar_coords import PolarCoords
from util.range import Range
from util.a_star import AStarNumpyArray

from .road_agent import RoadAgent
from .building import Building
from .plot import Road, RoadPiece


class RoadConnectorAgent(RoadAgent):
    def __init__(self, world, min_improvement_factor, search_radius: Range, minimum_eval: float):
        super().__init__(world)
        self.search_radius = search_radius
        self.minimum_eval = minimum_eval
        self.min_improvement_factor = min_improvement_factor

    def step(self, n: int):
        if n % 5 != 0:
            return

        all_nodes = []
        for road in self.world.roads:
            all_nodes.append(road.road_pieces[0].nodes[0])
            for road_piece in road.road_pieces:
                all_nodes.append(road_piece.nodes[1])

        all_nodes = list(set(all_nodes))
        if len(all_nodes) < 5:
            return

        best_improvement_factor = 0
        current_node1 = None
        current_node2 = None
        for node1 in all_nodes:
            for node2 in all_nodes:
                if node1 != node2:
                    direct_distance = self.direct_distance(node1, node2)
                    if direct_distance > 80:
                        continue
                    improvement_factor = self.road_distance(node1, node2) / direct_distance
                    # print("improvement_factor: ", improvement_factor)
                    if improvement_factor > best_improvement_factor:
                        best_improvement_factor = improvement_factor
                        current_node1 = node1
                        current_node2 = node2

        print("best improvement found: ", best_improvement_factor)
        if best_improvement_factor < self.min_improvement_factor:
            return

        road1 = self.world.get_road_from_node(current_node1)
        road2 = self.world.get_road_from_node(current_node2)

        width = road1.width - 1
        new_road = True
        extending_road2 = False
        if current_node1 in [road1.get_head_node(), road1.get_tail_node()]:
            new_road = False
            width = road1.width

        if current_node2 in [road2.get_head_node(), road2.get_tail_node()]:
            new_road = False
            extending_road2 = True
            width = road2.width

        road_pixels = tuple(line_to_pixels(Range(current_node1, current_node2), width))

        if not self.collides(road_pixels, bulldoze=True):
            if new_road:
                new_agent = RoadExtenderAgent(self.world, self.search_radius,
                                              nodes=[current_node1, current_node2], pixels=road_pixels,
                                              road_width=width, minimum_eval=self.minimum_eval)
                self.world.road_agents.append(new_agent)

                print("alleyway type road made !")
            else:
                if extending_road2:
                    self.world.process_new_road_pixels(new_pixels=road_pixels)
                    if current_node2 == road2.get_head_node():
                        piece = RoadPiece(nodes=(current_node2, current_node1), pixels=road_pixels)
                        road2.road_pieces.append(piece)
                    else:
                        piece = RoadPiece(nodes=(current_node1, current_node2), pixels=road_pixels)
                        road2.road_pieces.insert(0, piece)
                else:
                    self.world.process_new_road_pixels(new_pixels=road_pixels)
                    if current_node1 == road1.get_head_node():
                        piece = RoadPiece(nodes=(current_node1, current_node2), pixels=road_pixels)
                        road1.road_pieces.append(piece)
                    else:
                        piece = RoadPiece(nodes=(current_node2, current_node1), pixels=road_pixels)
                        road1.road_pieces.insert(0, piece)
            print("ROAD CONNECTED!@!!@!@")
            return

    def direct_distance(self, start: ivec2, end: ivec2):
        len = abs(start.x - end.x) + abs(start.y - end.y)
        return len

    def road_distance(self, start: ivec2, end: ivec2):
        return AStarNumpyArray(self.world.road_map.map, start, end).get_path_length()
