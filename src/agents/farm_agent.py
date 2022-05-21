import math
import numpy as np
from .agent import Agent
from .building import Building
import matplotlib.pyplot as plt

class FarmAgent(Agent):
    def __init__(self, world, food_bonus: int, workers: int, size: int):
        super().__init__(world)
        self.food_bonus = food_bonus
        self.workers    = workers
        self.size       = size

    def step(self, _):
        if self.world.food <= self.world.population:
            if self.try_build(self.size, Building.Type.Farm):
                self.world.food         += self.food_bonus
                self.world.free_workers -= self.workers
            else:
                # sometimes there is no room outside the walls for farms and then nothing ever gets build in the city
                # so we always get a little bit of food :)
                self.world.food += 1

    def evaluate_location(self, building: Building):
        score = np.random.uniform()

        if [building.plot.rect.middle.x, building.plot.rect.middle.y] in np.argwhere(self.world.walled_in_map.map):
            # never build farms inside the wall
            return -math.inf
        return score
