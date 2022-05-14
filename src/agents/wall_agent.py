import numpy as np
from scipy import spatial
from glm import ivec2

from util.range import Range

from mc.vectorUtil import line_to_pixels_numpy

from agents.agent import Agent
from agents.building import Building


# ==================================================================================================
# Constants
# ==================================================================================================


WALL_STEP          = 25
WALL_THICCNESS     = 2  # Half the thickness of the wall, including the center
WALL_INSIDE_MARGIN = 1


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

        # Set wall points in world

        for i in range(-1, len(wall_nodes_t)-1):
            wall_points_t = line_to_pixels_numpy(
                Range(ivec2(*wall_nodes_t[i]), ivec2(*wall_nodes_t[i+1])),
                width=WALL_THICCNESS
            )
            # TODO: make this a function
            wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,0] >= 0]
            wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,1] >= 0]
            wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,0] < self.world.wall_map.map.shape[0]]
            wall_points_t: np.ndarray = wall_points_t[wall_points_t[:,1] < self.world.wall_map.map.shape[0]]

            self.world.wall_map.map[tuple(np.transpose(wall_points_t))] = 1


    def evaluate_location(self, building: Building, height) -> float:
        raise NotImplementedError()
