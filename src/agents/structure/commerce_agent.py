import numpy as np

from gdpc.vector_tools import distance

from agents.plot import BuildingType, Plot
from .structure_agent import StructureAgent


class CommerceAgent(StructureAgent):
    def __init__(self, world, inventory: int, workers: int, price: int):
        super().__init__(world)
        self.price     = price
        self.inventory = inventory
        self.workers   = workers

    def step(self, _):
        if self.world.free_workers > 0 and self.world.goods > 0:
            if self.try_build(BuildingType.Commerce):
                self.world.income       -= self.price
                self.world.goods        -= self.inventory
                self.world.free_workers -= self.workers

    def evaluate_location(self, plot: Plot):
        score = np.random.uniform()

        for other in self.world.get_used_plots():
            dist = distance(plot.rect.offset, plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if   other.building_type is BuildingType.Commerce:
                score -= dist**3
            elif other.building_type is BuildingType.Residential:
                score -= dist**2
            elif other.building_type is BuildingType.Industry:
                score += dist**3

        # preference for commerce to be inside the wall
        if self.world.walled_in_map.map[plot.rect.middle.x, plot.rect.middle.y]:
            score += abs(score)*0.4
            score += 80

        return score
