import numpy as np
import scipy as sp
import glm
from glm import ivec2, vec2

from util.util import eprint

from mc.vectorUtil import Rect

from agents.building import Building
from agents.world import World
from agents.agent import Agent

WALL_STEP = 30



class WallAgent(Agent):
    # def __init__(self, world: World):
    #     super().__init__(world)


    def step(self, n: int):
        if n != WALL_STEP:
            return

        plot_points = (self.world.plot_map.map != 0)
        hull = sp.spatial.ConvexHull(plot_points)
        eprint(f"Wall hull: {hull}")




    def evaluate_location(self, building: Building, height) -> float:
        raise NotImplementedError()
