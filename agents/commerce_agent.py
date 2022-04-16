from math import sqrt
from agent import *
import numpy as np
from industry_agent import IndustryAgent
from population_agent import ResidentialAgent
import vectors as vec

class CommerceAgent(Agent):
    

    def __init__(self, world, inventory: int, workers: int, size: int):
        self.world = world
        self.inventory = inventory
        self.workers = workers
        self.size = size

    def step(self):
        if self.world.free_workers > 0 and self.world.goods > 0:
            if self.try_build(self.size):
                self.world.goods -= self.inventory
                self.world.free_workers -= self.workers

    def evaluate_location(self, location):
        score = np.random.uniform()
        for other in self.world.buildings:
            if other.type is type(self):
                distance = vec.distance2D(other.start,location.start)
                score -= distance**2 * 2
            elif other.type is ResidentialAgent:
                distance = vec.distance2D(other.start,location.start)
                score -= distance**2
            elif other.type is IndustryAgent:
                distance = vec.distance2D(other.start,location.start)
                score += distance**2 
        return score