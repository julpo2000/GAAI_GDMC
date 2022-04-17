import math
import numpy as np

from building import Building
from commerce_agent import CommerceAgent
from entertainment_agent import EntertainmentAgent
from farm_agent import FarmAgent
from industry_agent import IndustryAgent
from place_blocks import place_blocks
from polar_coords import PolarCoords
from population_agent import ResidentialAgent
import vectors as vec

class World:
    food = 0
    population = 0
    free_workers = 0
    goods = 0
    income = 0
    buildings: list[Building] = []

    def __init__(self, location_attempts: int):
        self.location_attempts = location_attempts

    def generate_coords(self, size):
        if len(self.buildings) > 0:
            avg = np.sum([math.sqrt(np.sum(((item.start + item.end)/2)**2)) for item in self.buildings]) / len(self.buildings)
            furthest_building: Building = max(self.buildings, key=lambda item: np.sum(((item.start + item.end)/2)**2) )
            furthest_building_size = abs(furthest_building.end[0] - furthest_building.start[0] + 1)
            furthest_building_centre = math.sqrt(np.sum(((furthest_building.start + furthest_building.end)/2)**2))
            max_r =  (avg * furthest_building_centre)**0.55 + (furthest_building_size/2.0) + (size/2.0) + 1
        else:
            avg = 0
            max_r = 1
        r = np.random.uniform((1*avg)**0.6, max_r)
        theta = np.random.uniform()
        centre = (PolarCoords(r, theta).to_cartesian()).astype(int) # round?
        half_size_end = int(size / 2.0)
        half_size_start = int( (size-0.5) / 2.0)
        half_diagonal_start = np.array([half_size_start,half_size_start])
        half_diagonal_end = np.array([half_size_end,half_size_end])
        start = (centre - half_diagonal_start)
        end = (centre + half_diagonal_end)
        # half_size = (size / 2.0) - 0.001
        # r_start = r-half_size
        # r_end = r+half_size
        # end = np.round(PolarCoords(r_end, theta).to_cartesian())
        # start = np.round(PolarCoords(r_start, theta).to_cartesian())
        return start, end

    def generate_locations(self, size, type) -> list[Building]:
        potential_locations = []
        for i in range(self.location_attempts):
            start, end = self.generate_coords(size)

            new_building = Building(start, end, type)
            overlap = False

            for building in self.buildings:
                if vec.are_boxes_colliding2D(new_building.start, new_building.end, building.start, building.end):
                    overlap = True
                    break
            if not overlap:
                potential_locations.append(new_building)

        return potential_locations

    def build(self, world_centre: np.array):
        for building in self.buildings:
            start = building.start
            start = world_centre + np.array([start[0], 0, start[1]])
            start = np.floor(start).astype(int) # Round?
            end = building.end
            end = world_centre + np.array([end[0], 0, end[1]])
            end = np.floor(end).astype(int)

            block_type = self.get_block_type(building)
            place_blocks(start, end, block_type)

    def get_block_type(self, building):
        if building.type is FarmAgent:
            return "brown_wool"
        elif building.type is ResidentialAgent:
            return "lime_wool"
        elif building.type is IndustryAgent:
            return "yellow_wool"
        elif building.type is CommerceAgent:
            return "blue_wool"
        elif building.type is EntertainmentAgent:
            return "magenta_wool"