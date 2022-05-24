import numpy as np

from mc.vectorUtil import distance

from .agent import Agent
from .building import Building


class IndustryAgent(Agent):
    def __init__(self, world, production: int, workers: int, income: int, size: int):
        super().__init__(world)
        self.production = production
        self.workers    = workers
        self.income     = income
        self.size       = size

    def step(self, _):
        if self.world.free_workers > 0 and self.world.goods < 7:
            if self.try_build(self.size, Building.Type.Industry):
                self.world.goods += self.production
                self.world.income += self.income
                self.world.free_workers -= self.workers

    def evaluate_location(self, building: Building):
        score = np.random.uniform()

        for other in self.world.buildings:
            dist = distance(other.plot.rect.offset, building.plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.type is Building.Type.Industry:
                score -= dist**2
            # elif other.type is ResidentialAgent:
            #     score -= distance**2
            # elif other.type is commerce_agent.CommerceAgent:
            #     score += distance**2

        if [building.plot.rect.middle.x, building.plot.rect.middle.y] in np.argwhere(self.world.walled_in_map.map):
            # preference for industry to be outside the wall
            score -= abs(score)*0.2
            score -= 100

        return score
