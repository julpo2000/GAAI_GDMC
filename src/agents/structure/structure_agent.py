import math
import numpy as np

from agents.agent import Agent
from agents.plot import Plot, BuildingType


class StructureAgent(Agent):
    def try_build(self, building_type: BuildingType):
        potential_plots = self.world.get_unused_plots()
        if not potential_plots:
            return False
        location_score = [self.evaluate_location(plot) for plot in potential_plots]
        max_index = np.argmax(location_score)
        if location_score[max_index] == -math.inf:
            return False
        best_plot = potential_plots[max_index]
        best_plot.building_type = building_type
        return True

    def evaluate_location(self, plot: Plot) -> float:
        raise NotImplementedError()
