from math import sqrt
from agent import *
import numpy as np

from population_agent import ResidentialAgent
import vectors as vec

class IndustryAgent(Agent):
    

    def __init__(self, world, production: int, workers: int, size: int):
        self.world = world
        self.production = production
        self.workers = workers
        self.size = size

    def step(self):
        if self.world.free_workers > 0 and self.world.goods < 7:
            if self.try_build(self.size):
                self.world.goods += self.production
                self.world.free_workers -= self.workers

    def evaluate_location(self, location):
        import commerce_agent
        score = np.random.uniform()
        for other in self.world.buildings:
            if other.type is type(self):
                distance = vec.distance2D(other.start,location.start)
                score -= distance**2 * 2
            if other.type is ResidentialAgent:
                distance = vec.distance2D(other.start,location.start)
                score -= distance**2
            elif other.type is commerce_agent.CommerceAgent:
                distance = vec.distance2D(other.start,location.start)
                score += distance**2
        return score