import math
import numpy as np

from agents.plot import BuildingType, Plot
from .structure_agent import StructureAgent


class FarmAgent(StructureAgent):
    def __init__(self, world, food_bonus: int, workers: int):
        super().__init__(world)
        self.food_bonus = food_bonus
        self.workers    = workers

    def step(self, _):
        if self.world.food <= self.world.population:
            if self.try_build(BuildingType.Farm):
                self.world.food         += self.food_bonus
                self.world.free_workers -= self.workers
            else:
                # sometimes there is no room outside the walls for farms and then nothing ever gets built in the city
                # so we always get a little bit of food :)
                self.world.food += 1

    def evaluate_location(self, plot: Plot):
        score = np.random.uniform()
        # never build farms inside the wall
        if self.world.walled_in_map.map[plot.rect.middle.x, plot.rect.middle.y]:
            return -math.inf
        return score
