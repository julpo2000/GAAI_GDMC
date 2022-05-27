import numpy as np

from mc.vectorUtil import distance

from .agent import Agent
from .building import Building
from .industry_agent import IndustryAgent


class ResidentialAgent(Agent):
    def __init__(self, world, population_bonus: int, size: int):
        super().__init__(world)
        self.population_bonus = population_bonus
        self.size             = size

    def step(self, _):
        self.world.food += 2
        if self.world.food > self.world.population:
            if self.try_build(self.size, Building.Type.Residential):
                self.world.population   += self.population_bonus
                self.world.free_workers += self.population_bonus

    def evaluate_location(self, building: Building):
        score = np.random.uniform()

        for other in self.world.buildings:
            dist = distance(other.plot.rect.offset, building.plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.type is Building.Type.Residential:
                score -= dist**3
            # elif other.type is commerce_agent.CommerceAgent:
            #     score -= distance**2
            elif other.type is Building.Type.Industry:
                score += dist**2

        if [building.plot.rect.middle.x, building.plot.rect.middle.y] in np.argwhere(self.world.walled_in_map.map):
            # preference for residential to be inside the wall
            score += abs(score)*0.5
            score += 100

        return score
