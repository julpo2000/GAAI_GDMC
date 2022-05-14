import numpy as np

from mc.vectorUtil import distance

from .agent import Agent
from .building import Building
from .industry_agent import IndustryAgent
from .residential_agent import ResidentialAgent


class EntertainmentAgent(Agent):
    def __init__(self, world, price: int, workers: int, size: int):
        super().__init__(world)
        self.price   = price
        self.workers = workers
        self.size    = size


    def step(self, _):
        if self.world.free_workers > 0 and self.world.income > 0:
            if self.try_build(self.size, Building.Type.Entertainment):
                self.world.income       -= self.price
                self.world.free_workers -= self.workers


    def evaluate_location(self, building: Building):
        score = np.random.uniform()
        for other in self.world.buildings:
            dist = distance(other.plot.rect.offset, building.plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.type is Building.Type.Entertainment:
                score += dist**3
            elif other.type is Building.Type.Residential:
                score -= dist**2
            elif other.type is Building.Type.Industry:
                score += dist**3
        return score
