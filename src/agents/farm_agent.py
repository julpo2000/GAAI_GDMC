import numpy as np

from .agent import Agent
from .building import Building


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


    def evaluate_location(self, building: Building):
        return np.random.uniform()
