import math

import numpy as np

from .world import World
from .building import Building
from glm import ivec2


class Agent:
    def __init__(self, world: World):
        self.world = world

    def step(self, n: int) -> None:
        raise NotImplementedError()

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

    # [margin] must be at least wall_agent.REQUIRED_PLOT_MARGIN. Sadly, it cannot be imported due
    # to circularity.
    def is_in_build_area(self, point: ivec2, margin=10):
        if point.x + margin >= self.world.build_rect.size.x:
            return False

        if point.x - margin < 0:
            return False

        if point.y + margin >= self.world.build_rect.size.y:
            return False

        if point.y - margin < 0:
            return False

        return True
