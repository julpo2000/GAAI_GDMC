import numpy as np

from .world import World
from .building import Building
from glm import ivec2


class Agent:
    def __init__(self, world: World):
        self.world = world

    def step(self, n: int) -> None:
        raise NotImplementedError()

    def try_build(self, size: int, buildingType: Building.Type):
        potential_buildings = [Building(loc, buildingType) for loc in self.world.plots]
        if not potential_buildings:
            return False
        location_score = [self.evaluate_location(building) for building in potential_buildings]
        max_index = np.argmax(location_score)
        best_building = potential_buildings[max_index]
        self.world.buildings.append(best_building)
        self.world.plots.remove(best_building.plot)
        return True

    def evaluate_location(self, building: Building, height) -> float:
        raise NotImplementedError()

    def is_in_build_area(self, point: ivec2, margin=10):
        if point.x + self.world.road_map.rect.middle.x + margin >= self.world.true_world_rect.size.x:
            return False

        if point.x + self.world.road_map.rect.middle.x - margin < 0:
            return False

        if point.y + self.world.road_map.rect.middle.y + margin >= self.world.true_world_rect.size.y:
            return False

        if point.y + self.world.road_map.rect.middle.y - margin < 0:
            return False

        return True
