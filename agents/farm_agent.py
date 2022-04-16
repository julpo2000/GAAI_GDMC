from math import sqrt
from agent import *
import numpy as np

class FarmAgent(Agent):
    

    def __init__(self, world, food_bonus: int, workers: int, size: int):
        self.world = world
        self.food_bonus = food_bonus
        self.workers = workers
        self.size = size

    def step(self):
        if self.world.food <= self.world.population:
            if self.try_build(self.size):
                self.world.food += self.food_bonus
                self.world.free_workers -= self.workers

    def evaluate_location(self, location):
        return np.random.uniform()