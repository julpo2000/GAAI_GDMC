from typing import List
from itertools import chain, combinations

from glm import ivec2
import astar

from gdpc.vector_tools import l1Distance
from mc.legacy_functions import line_to_pixels
from util.range import Range

from .road_agent import RoadAgent
from .road_extender_agent import RoadExtenderAgent
from .plot import RoadPiece


class RoadConnectorAgent(RoadAgent):
    def __init__(self, world, min_improvement_factor, search_radius: Range, minimum_eval: float):
        super().__init__(world)
        self.search_radius = search_radius
        self.minimum_eval = minimum_eval
        self.min_improvement_factor = min_improvement_factor

    def step(self, n: int):
        if n % 3 != 0:
            return

        connector_options = self.get_connector_possibilities()
        if not connector_options:
            return

        connector_options.sort(key=lambda x: x[1])

        for connection in connector_options:
            node1 = connection[0][0]
            node2 = connection[0][1]

            road1 = self.world.get_road_from_node(node1)
            road2 = self.world.get_road_from_node(node2)

            width = road1.width - 1
            new_road = True
            extending_road2 = False
            if node1 in [road1.get_head_node(), road1.get_tail_node()]:
                new_road = False
                width = road1.width

            if node2 in [road2.get_head_node(), road2.get_tail_node()]:
                new_road = False
                extending_road2 = True
                width = road2.width

            road_pixels = tuple(line_to_pixels(Range(node1, node2), width))

            evaluation = self.evaluate_road_pixels(road_pixels, nodes=[node1, node2])
            if evaluation < self.minimum_eval:
                continue

            if not self.collides(road_pixels, bulldoze=True):
                if new_road:
                    if width < 3:
                        width = 3
                    new_agent = RoadExtenderAgent(self.world, self.search_radius,
                                                  nodes=[node1, node2], pixels=road_pixels,
                                                  road_width=width, minimum_eval=self.minimum_eval)
                    self.world.road_agents.append(new_agent)

                    print("alleyway type road made !")
                else:
                    if extending_road2:
                        self.world.process_new_road_pixels(new_pixels=road_pixels)
                        if node2 == road2.get_head_node():
                            piece = RoadPiece(nodes=(node2, node1), pixels=road_pixels)
                            road2.road_pieces.append(piece)
                        else:
                            piece = RoadPiece(nodes=(node1, node2), pixels=road_pixels)
                            road2.road_pieces.insert(0, piece)
                    else:
                        self.world.process_new_road_pixels(new_pixels=road_pixels)
                        if node1 == road1.get_head_node():
                            piece = RoadPiece(nodes=(node1, node2), pixels=road_pixels)
                            road1.road_pieces.append(piece)
                        else:
                            piece = RoadPiece(nodes=(node2, node1), pixels=road_pixels)
                            road1.road_pieces.insert(0, piece)

                print("road connected!")
                return

    def get_connector_possibilities(self):
        connector_options = []
        all_nodes: List[ivec2] = []
        for road in self.world.roads:
            all_nodes.append(road.road_pieces[0].nodes[0])
            for road_piece in road.road_pieces:
                all_nodes.append(road_piece.nodes[1])

        all_nodes = list(set(all_nodes))
        if len(all_nodes) < 5:
            return

        for (node1, node2) in combinations(all_nodes, 2):
            if node1 == node2:
                continue
            direct_distance = l1Distance(node1, node2)
            if direct_distance > 80:
                continue
            # This could be further optimized by computing the road distances for all
            # node pairs at once with a specialized algorithm.
            improvement_factor = self.road_distance(node1, node2) / direct_distance
            if improvement_factor > self.min_improvement_factor:
                connector_options.append(((node1, node2), direct_distance))

        return connector_options

    def road_distance(self, start: ivec2, end: ivec2):
        def astar_neighbors(node: ivec2):
            # This could be further optimized by realizing that, for each subgenerator, there's only
            # at most one road piece per road that connects to [node].
            # Of course it would be /way/ more optimal if road nodes just stored their neighbors.
            return chain(
                (
                    road_piece.nodes[0]
                    for road in self.world.roads
                    for road_piece in road.road_pieces
                    if road_piece.nodes[1] == node
                ),
                (
                    road_piece.nodes[1]
                    for road in self.world.roads
                    for road_piece in road.road_pieces
                    if road_piece.nodes[0] == node
                )
            )

        path = astar.find_path(
            start,
            end,
            neighbors_fnct               = astar_neighbors,
            distance_between_fnct        = l1Distance,
            heuristic_cost_estimate_fnct = l1Distance
        )

        if not path: return 0

        path = list(path)
        return sum(l1Distance(path[i], path[i+1]) for i in range(len(path)-1))
