from typing import List
import numpy as np
from scipy import spatial, ndimage
import glm
from glm import ivec2, vec2
import astar

from util.range import Range
from util.a_star import neighbors

from mc.vectorUtil import Rect, distance, l1Distance, line_to_pixels_numpy, perpendicular

from agents.agent import Agent
from agents.building import Building


# ==================================================================================================
# Constants
# ==================================================================================================


WALL_STEP          = 25
WALL_THICCNESS     = 2  # Half the thickness of the wall, including the center
WALL_INSIDE_MARGIN = 1
WALL_BUILD_AREA_MARGIN = WALL_THICCNESS + 1


# ==================================================================================================
# Implementation
# ==================================================================================================


class WallAgent(Agent):
    # def __init__(self, world: World):
    #     super().__init__(world)


    def step(self, n: int):
        if n != WALL_STEP: # Build a wall only once, at WALL_STEP
            return

        if not self.world.plots: # No need to build a wall if there's nothing to protect
            return

        # Compute wall node points

        plot_points_t = np.argwhere(self.world.plot_map.map)
        plot_point_mean = np.mean(plot_points_t, axis=0)

        convex_hull = spatial.ConvexHull(plot_points_t)
        wall_nodes_t = plot_points_t[convex_hull.vertices]

        wall_nodes_t = wall_nodes_t + np.sign(wall_nodes_t - plot_point_mean) * (WALL_THICCNESS + WALL_INSIDE_MARGIN)
        wall_nodes_t: np.ndarray = wall_nodes_t.astype(int)

        print(wall_nodes_t)

        # Set wall points in world

        new_wall_map = np.zeros(self.world.wall_map.map.shape)

        for i in range(-1, len(wall_nodes_t)-1):
            wall_vecs = self.get_wall_between(ivec2(*wall_nodes_t[i]), ivec2(*wall_nodes_t[i+1]))
            if wall_vecs:
                new_wall_map[tuple(np.transpose(np.array(wall_vecs)))] = 1

        new_wall_map = ndimage.binary_dilation(new_wall_map, iterations=WALL_THICCNESS-1)
        self.world.wall_map.map |= new_wall_map

        # for i in range(-1, len(wall_nodes_t)-1):
        #     wall_points_t = line_to_pixels_numpy(
        #         Range(ivec2(*wall_nodes_t[i]), ivec2(*wall_nodes_t[i+1])),
        #         width=WALL_THICCNESS
        #     )
        #     # TODO: make this a function
        #     wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,0] >= 0]
        #     wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,1] >= 0]
        #     wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,0] < self.world.wall_map.map.shape[0]]
        #     wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,1] < self.world.wall_map.map.shape[0]]

        #     self.world.wall_map.map[tuple(np.transpose(wall_points_t))] = 1


    def get_wall_between(self, first: ivec2, last: ivec2) -> List[ivec2]:
        dilated_plot_map  = ndimage.binary_dilation(self.world.plot_map.map,         iterations=WALL_THICCNESS)
        dilated_road_map  = ndimage.binary_dilation(self.world.road_map.map,         iterations=WALL_THICCNESS)
        dilated_water_map = ndimage.binary_dilation(self.world.world_data.water_map, iterations=WALL_THICCNESS+1) # Not sure why the +1 is needed
        water_edge_map    = dilated_water_map - self.world.world_data.water_map

        valid_wall_rect = Rect(size=self.world.build_rect.size).eroded(WALL_BUILD_AREA_MARGIN)

        if (not valid_wall_rect.contains(first) or not valid_wall_rect.contains(last)):
            return []

        straight_line_points_t = line_to_pixels_numpy(Range(first, last))
        mean_height = np.mean(self.world.world_data.heightmap[tuple(np.transpose(straight_line_points_t))])

        straight_direction = last - first

        def astar_neighbors(point: ivec2):
            return [
                point
                for point in neighbors(point, valid_wall_rect, diagonal=True)
                if not dilated_plot_map[point.x, point.y] # No building on top of plots!
            ]

        def astar_distance_between(point_a: ivec2, point_b: ivec2):
            cost_base = distance(point_a, point_b) # sqrt(2) for diagonals

            # We want the high ground!
            height_a = self.world.world_data.heightmap[point_a.x, point_a.y]
            height_b = self.world.world_data.heightmap[point_b.x, point_b.y]
            height = height_a + height_b / 2
            cost_height = max(0, 3 - 0.5 * (height - mean_height))

            # We'd rather avoid roads, but they're not so bad
            cost_road = 0.25 if dilated_road_map[point_b.x, point_b.y] else 0

            # We'd REALLY like to avoid water
            # Still, the penalty shouldn't be too high, or we can get some super wonky evasive
            # manouvers.
            cost_water = 5 if self.world.world_data.water_map[point_b.x, point_b.y] else 0

            # Being next to water is great, though!
            cost_not_next_to_water = .25 if not water_edge_map[point_b.x, point_b.y] else 0

            # Never go back!
            direction = vec2(point_a - point_b)
            is_backward = glm.dot(direction, vec2(straight_direction)) > 0
            cost_backward = 20 if is_backward else 0

            # We prefer being convex over concave: more space for the same amount of wall!
            # This computation uses the fact that the the convex hull points go counter-clockwise,
            # so the outside of the wall is to the right of first->last.
            is_concave = glm.dot(vec2(point_b - first), vec2(perpendicular(straight_direction))) < 0
            cost_concave = 0.1 if is_concave else 0

            return cost_base + cost_height + cost_road + cost_water + cost_not_next_to_water + cost_backward + cost_concave

        path = astar.find_path(
            start          = first,
            goal           = last,
            neighbors_fnct = astar_neighbors,
            heuristic_cost_estimate_fnct = l1Distance,
            distance_between_fnct        = astar_distance_between
        )

        return list(path) if path is not None else []


    def evaluate_location(self, building: Building, height) -> float:
        raise NotImplementedError()
