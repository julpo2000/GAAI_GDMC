import numpy as np

from .world import World
from .building import Building


class Agent:
    def __init__(self, world: World):
        self.world = world

    def step(self) -> None:
        raise NotImplementedError()

    def try_build(self, size: int, buildingType: Building.Type):
        potential_buildings = [Building(loc, buildingType) for loc in self.world.generate_locations(size)]
        if not potential_buildings:
            return False
        location_score = [self.evaluate_location(building) for building in potential_buildings]
        max_index = np.argmax(location_score)
        best_building = potential_buildings[max_index]
        self.world.buildings.append(best_building)
        return True

    def evaluate_location(self, building: Building) -> float:
        raise NotImplementedError()
