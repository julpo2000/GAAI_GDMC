from math import sqrt
from agent import *
import numpy as np
from industry_agent import IndustryAgent
from population_agent import ResidentialAgent
import vectors as vec

class CommerceAgent(Agent):
    

    def __init__(self, world, inventory: int, workers: int, price: int, size: int):
        self.world = world
        self.price = price
        self.inventory = inventory
        self.workers = workers
        self.size = size

    def step(self):
        if self.world.free_workers > 0 and self.world.goods > 0:
            if self.try_build(self.size):
                self.world.income -= self.price
                self.world.goods -= self.inventory
                self.world.free_workers -= self.workers

    def evaluate_location(self, location):
        score = np.random.uniform()
        for other in self.world.buildings:
            distance = vec.distance2D(other.start,location.start)
            # if distance > location.size*5:
            #     continue
            if other.type is type(self):
                score -= distance**3
            elif other.type is ResidentialAgent:
                score -= distance**2
            elif other.type is IndustryAgent:
                score += distance**3
        return score