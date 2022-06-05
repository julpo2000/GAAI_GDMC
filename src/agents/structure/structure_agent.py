import math
import numpy as np

from agents.agent import Agent
from .building import Building


class StructureAgent(Agent):
    def try_build(self, size: int, building_type: Building.Type):
        potential_buildings = [Building(loc, building_type) for loc in self.world.plots]
        if not potential_buildings:
            return False
        location_score = [self.evaluate_location(building) for building in potential_buildings]
        max_index = np.argmax(location_score)
        if location_score[max_index] == -math.inf:
            return False
        best_building = potential_buildings[max_index]
        self.world.buildings.append(best_building)
        self.world.plots.remove(best_building.plot)
        return True

    def evaluate_location(self, building: Building) -> float:
        raise NotImplementedError()
