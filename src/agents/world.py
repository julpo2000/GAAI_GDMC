from typing import List
import numpy as np
from glm import ivec2, ivec3
from mc.map_matrix import CenterMappedMatrix

from util.polar_coords import PolarCoords

from mc.vectorUtil import XYZ, Area, length, length2, Rect, Transform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea

from .building import Building


def get_block_type(buildingType: Building.Type):
    if buildingType is Building.Type.Farm:
        return "brown_wool"
    if buildingType is Building.Type.Residential:
        return "lime_wool"
    if buildingType is Building.Type.Industry:
        return "yellow_wool"
    if buildingType is Building.Type.Commerce:
        return "blue_wool"
    if buildingType is Building.Type.Entertainment:
        return "magenta_wool"
    raise ValueError("Invalid building type")


class World:
    food = 0
    population = 0
    free_workers = 0
    goods = 0
    income = 0
    buildings: List[Building] = []


    def __init__(self, location_attempts: int, true_world_rect: Rect):
        self.location_attempts = location_attempts
        self.true_world_rect = true_world_rect
        self.road_map = CenterMappedMatrix(true_world_rect)
        self.plot_map = CenterMappedMatrix(true_world_rect)
        self.road_agents = []


    def generate_coords(self, size: int):
        if self.buildings:
            avg: float = np.mean([length(building.rect.middle) for building in self.buildings])
            furthest_building: Building = max(self.buildings, key=lambda building: length2(building.rect.middle))
            furthest_building_distance = length(furthest_building.rect.middle)
            max_r: float =  (avg * furthest_building_distance)**0.55 + (furthest_building.rect.size.x/2.0) + (size/2.0) + 1 # TODO Arthur note: That .55 is a magic number to me. Also, yeah, you only used size.x
        else:
            avg   = 0.0
            max_r = 1.0
        r = np.random.uniform((1*avg)**0.6, max_r)
        theta = np.random.uniform()
        center = ivec2(PolarCoords(r, theta).to_cartesian()) # round?
        half_size_end   = int(size / 2.0)
        half_size_start = int((size-0.5) / 2.0)
        half_diagonal_start = ivec2(half_size_start, half_size_start)
        half_diagonal_end   = ivec2(half_size_end,   half_size_end)
        start = center - half_diagonal_start
        end   = center + half_diagonal_end
        # half_size = (size / 2.0) - 0.001
        # r_start = r-half_size
        # r_end = r+half_size
        # end = np.round(PolarCoords(r_end, theta).to_cartesian())
        # start = np.round(PolarCoords(r_start, theta).to_cartesian())
        return Rect(start, end - start + 1)


    def generate_locations(self, size: int) -> List[Rect]:
        potential_locations = []
        for _ in range(self.location_attempts):
            new_location = self.generate_coords(size)

            if all(not new_location.collides(building.rect) for building in self.buildings):
                potential_locations.append(new_location)

        return potential_locations


    def build(self, itf: Interface, transform: Transform):
        itf.transform.push(transform)

        for building in self.buildings:
            block_type = get_block_type(building.type)
            placeArea(itf, building.rect.toArea(sizeY=1), Block(block_type))

        itf.transform.pop(transform)

    def build_roads(self, itf: Interface, transform: Transform):
        itf.transform.push(transform)
        for pos in self.road_map.rect.inner:
            if self.road_map.map[pos.x][pos.y] == 1:
                placeArea(itf, Area(ivec3(pos.x,0,pos.y),XYZ), Block("black_wool"))
        for pos in self.plot_map.rect.inner:
            if self.plot_map.map[pos.x][pos.y] == 1:
                placeArea(itf, Area(ivec3(pos.x,0,pos.y),XYZ), Block("red_wool"))
        itf.transform.pop(transform)
