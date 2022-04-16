from math import dist, sqrt
from agent import *
import numpy as np
import vectors as vec

class ResidentialAgent(Agent):
    

    def __init__(self, world, population_bonus: int, size: int):
        self.world = world
        self.population_bonus = population_bonus
        self.size = size

    def step(self):
        if self.world.food > self.world.population:
            if self.try_build(self.size):
                self.world.population += self.population_bonus
                self.world.free_workers += self.population_bonus

    

    def evaluate_location(self, location):
        import commerce_agent
        import industry_agent
        score = np.random.uniform()
        for other in self.world.buildings:
            if other.type is type(self):
                distance = vec.distance2D(other.start,location.start)
                score -= distance**3
            elif other.type is commerce_agent.CommerceAgent:
                distance = vec.distance2D(other.start,location.start)
                score -= distance**2 
            elif other.type is industry_agent.IndustryAgent:
                distance = vec.distance2D(other.start,location.start)
                score += distance**3 
        return score