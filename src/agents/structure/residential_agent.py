import numpy as np

from gdpc.vector_tools import distance

from agents.plot import BuildingType, Plot
from .structure_agent import StructureAgent


class ResidentialAgent(StructureAgent):
    def __init__(self, world, population_bonus: int):
        super().__init__(world)
        self.population_bonus = population_bonus

    def step(self, _):
        self.world.food += 2
        if self.world.food > self.world.population:
            if self.try_build(BuildingType.Residential):
                self.world.population   += self.population_bonus
                self.world.free_workers += self.population_bonus

    def evaluate_location(self, plot: Plot):
        score = np.random.uniform()

        for other in self.world.get_used_plots():
            dist = distance(other.rect.offset, plot.rect.offset)
            # if distance > location.size*5:
            #     continue
            if other.building_type is BuildingType.Residential:
                score -= dist**3
            elif other.building_type is BuildingType.Industry:
                score += dist**2

        # preference for residential to be inside the wall
        if self.world.walled_in_map.map[plot.rect.middle.x, plot.rect.middle.y]:
            score += abs(score)*0.5
            score += 100

        return score
