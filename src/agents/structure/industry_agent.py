import numpy as np

from gdpc.vector_tools import distance

from agents.plot import BuildingType, Plot
from .structure_agent import StructureAgent


class IndustryAgent(StructureAgent):
    def __init__(self, world, production: int, workers: int, income: int):
        super().__init__(world)
        self.production = production
        self.workers    = workers
        self.income     = income

    def step(self, _):
        if self.world.free_workers > 0 and self.world.goods < 7:
            if self.try_build(BuildingType.Industry):
                self.world.goods += self.production
                self.world.income += self.income
                self.world.free_workers -= self.workers

    def evaluate_location(self, plot: Plot):
        score = np.random.uniform()

        for other in self.world.get_used_plots():
            dist = distance(other.rect.offset, plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.building_type is BuildingType.Industry:
                score -= dist**2

        # preference for industry to be outside the wall
        if self.world.walled_in_map.map[plot.rect.middle.x, plot.rect.middle.y]:
            score -= abs(score)*0.2
            score -= 100

        return score
