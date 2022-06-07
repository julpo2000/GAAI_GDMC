import numpy as np

from mc.vectorUtil import distance

from agents.plot import BuildingType, Plot
from .structure_agent import StructureAgent


class EntertainmentAgent(StructureAgent):
    def __init__(self, world, price: int, workers: int):
        super().__init__(world)
        self.price   = price
        self.workers = workers

    def step(self, _):
        if self.world.free_workers > 0 and self.world.income > 0:
            if self.try_build(BuildingType.Entertainment):
                self.world.income       -= self.price
                self.world.free_workers -= self.workers

    def evaluate_location(self, plot: Plot):
        score = np.random.uniform()
        for other in self.world.get_used_plots():
            dist = distance(other.rect.offset, plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.building_type is BuildingType.Entertainment:
                score += dist**3
            elif other.building_type is BuildingType.Residential:
                score -= dist**2
            elif other.building_type is BuildingType.Industry:
                score += dist**3
        return score
