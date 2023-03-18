from typing import List
import numpy as np
from scipy import spatial, ndimage
from skimage.morphology import flood_fill
import glm
from glm import ivec2, vec2
import astar

from util.util import eprint
from util.range import Range

from gdpc.vector_tools import Rect, distance, perpendicular
from mc.legacy_functions import line_to_pixels_numpy

from agents.a_star import neighbors
from agents.world import World
from agents.agent import Agent
from agents.wall import Wall

from structures.wall import WALL_THICCNESS


# ==================================================================================================
# Constants
# ==================================================================================================


WALL_INSIDE_MARGIN     = 2  # Minimum distance between the wall and plots (on wall creation)
WALL_BUILD_AREA_MARGIN = 1  # Minimum distance between the wall and the world rect edge

# The margin that plots need to keep from the world rect edge such that the wall has enough space
# to surround them.
WALL_REQUIRED_PLOT_MARGIN = 2*WALL_THICCNESS - 1 + WALL_INSIDE_MARGIN + WALL_BUILD_AREA_MARGIN


# ==================================================================================================
# Implementation
# ==================================================================================================


# A ton of quantities that scale with the build area are defined in terms of the number returned by
# this function. DON'T CHANGE IT UNLESS YOU KNOW WHAT YOU'RE DOING.
# Yes, this is terrible spaghetti code.
def best_wall_step(world_rect: Rect):
    """ Returns the step at which the wall should be built, given [world_rect]. """
    # Scale linearly with the sum of the world rect dimensions. Not sure if that makes sense tbh.
    size_sum = world_rect.size.x + world_rect.size.y

    # Straight line through two reference points
    MIN         = 4
    REF_POINT_1 = ivec2(256+256,  7)
    REF_POINT_2 = ivec2(512+512, 20)

    DIFFERENCE = REF_POINT_2 - REF_POINT_1
    return max(MIN, int(round(REF_POINT_1.y + (size_sum - REF_POINT_1.x) * DIFFERENCE.y / DIFFERENCE.x)))


class WallAgent(Agent):
    def __init__(self, world: World, wall_step: int):
        super().__init__(world)
        self.wall_step = wall_step


    def step(self, n: int):
        if n != self.wall_step: # Build a wall only once, at self.wall_step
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

        eprint(f"Wall nodes:\n{wall_nodes_t}")

        # Set wall points in world

        wall_succesful: bool = True

        for i in range(-1, len(wall_nodes_t)-1):
            eprint(f"Pathfinding between wall node pair {i+2}/{len(wall_nodes_t)}")
            nodes = (ivec2(*wall_nodes_t[i]), ivec2(*wall_nodes_t[i+1]))
            wall_points = self.get_wall_between(*nodes)
            if not wall_points:
                wall_succesful = False
                continue
            wall_point_indices = tuple(np.transpose(np.array(wall_points)))
            wall_segment_map = np.zeros(self.world.wall_map.map.shape)
            wall_segment_map[wall_point_indices] = 1
            wall_segment_map = ndimage.binary_dilation(wall_segment_map, iterations=WALL_THICCNESS-1)
            self.world.walls.append(Wall(nodes, wall_point_indices, np.nonzero(wall_segment_map)))
            self.world.wall_map.map |= wall_segment_map

        if wall_succesful:
            self.world.walled_in_map.map |= self.world.wall_map.map
            self.world.walled_in_map.map = flood_fill(self.world.walled_in_map.map, tuple(plot_point_mean.astype(int)), 1)


    def get_wall_between(self, first: ivec2, last: ivec2) -> List[ivec2]:
        dilated_plot_map      = ndimage.binary_dilation(self.world.plot_map.map,             iterations=WALL_THICCNESS-1+WALL_INSIDE_MARGIN)
        dilated_road_map      = ndimage.binary_dilation(self.world.road_map.map,             iterations=WALL_THICCNESS+2)
        dilated_water_map     = ndimage.binary_dilation(self.world.world_data.water_map,     iterations=WALL_THICCNESS+1)
        dilated_structure_map = ndimage.binary_dilation(self.world.world_data.structure_map, iterations=WALL_THICCNESS+1)
        water_edge_map    = dilated_water_map - self.world.world_data.water_map

        valid_wall_rect = Rect(size=self.world.build_rect.size).eroded(WALL_THICCNESS - 1 + WALL_BUILD_AREA_MARGIN)

        if (not valid_wall_rect.contains(first) or not valid_wall_rect.contains(last)):
            eprint("Failed to connect two wall nodes! Nothing will be walled-in.")
            return []

        straight_line_points_t = line_to_pixels_numpy(Range(first, last))
        mean_height = np.mean(self.world.world_data.heightmap[tuple(np.transpose(straight_line_points_t))])

        straight_direction = vec2(last - first)

        def astar_neighbors(point: ivec2):
            return (
                neighbor
                for neighbor in neighbors(point, valid_wall_rect, diagonal=True)
                if (
                    not dilated_plot_map[neighbor.x, neighbor.y] and # No building on top of plots!
                    glm.dot(vec2(neighbor - point), straight_direction) >= 0 # Never go back!
                )
            )

        def astar_distance_between(point_a: ivec2, point_b: ivec2):
            cost_base = distance(point_a, point_b) # sqrt(2) for diagonals

            # We want the high ground!
            height = self.world.world_data.heightmap[point_b.x, point_b.y]
            cost_height = max(0, 5 - 0.5 * (height - mean_height))

            # We'd rather avoid roads, but they're not so bad ## Jelmer note: fuck roads
            cost_road = 2 if dilated_road_map[point_b.x, point_b.y] else 0

            # We'd REALLY like to avoid water
            # Still, the penalty shouldn't be too high, or we can get some super wonky evasive
            # manouvers.
            cost_water = 10 if self.world.world_data.water_map[point_b.x, point_b.y] else 0

            # Being next to water is great, though!
            cost_not_next_to_water = .15 if not water_edge_map[point_b.x, point_b.y] else 0

            # Try to not obliterate the natives
            cost_structure = 25 if dilated_structure_map[point_b.x, point_b.y] else 0

            # We prefer being convex over concave: more space for the same amount of wall!
            # This computation uses the fact that the the convex hull points go counter-clockwise,
            # so the outside of the wall is to the right of first->last.
            # TODO got error here after update to gdpc 6.0.x , had to add this cast to vec2
            is_concave = glm.dot(vec2(point_b - first), vec2(perpendicular(straight_direction))) < 0
            cost_concave = .15 if is_concave else 0

            return cost_base + cost_height + cost_road + cost_water + cost_not_next_to_water + cost_structure + cost_concave

        path = astar.find_path(
            start          = first,
            goal           = last,
            neighbors_fnct = astar_neighbors,
            heuristic_cost_estimate_fnct = distance,
            distance_between_fnct        = astar_distance_between
        )

        # Fall back to the straight path if pathfinding failed for some reason
        if path is None:
            eprint("Pathfinding between two wall nodes failed! Falling back to a straight line.")
            return [ivec2(*point) for point in straight_line_points_t]

        return list(path)
