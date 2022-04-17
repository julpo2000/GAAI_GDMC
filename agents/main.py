# Modified by: Vincent Prins, s1935763

#! /usr/bin/python3
"""### Generate an example village.

The source code of this module contains examples for:
* Retrieving the build area
* Basic heightmap functionality
* Single block placement
* Batch block placement

It is not meant to be imported.
"""
__all__ = []
# __version__

import math
import numpy as np
from agent import Agent
from agent_simulator import AgentSimulator
from commerce_agent import CommerceAgent
from entertainment_agent import EntertainmentAgent
from farm_agent import FarmAgent
from industry_agent import IndustryAgent


import interfaceUtils
import mapUtils
from population_agent import ResidentialAgent
from worldLoader import WorldSlice
from place_blocks import *
from world import World


# x position, z position, x size, z size
area = (0, 0, 128, 128)  # default build area
heightmap = []

# see if a build area has been specified
# you can set a build area in minecraft using the /setbuildarea command
buildArea = interfaceUtils.requestBuildArea()
if buildArea != -1:
    x1 = buildArea["xFrom"]
    z1 = buildArea["zFrom"]
    x2 = buildArea["xTo"]
    z2 = buildArea["zTo"]
    area = (x1, z1, x2 - x1, z2 - z1)


def get_area_vectors(area):
    area_x_start = area[0]
    area_x_end = area[0] + area[2] - 1
    area_z_start = area[1]
    area_z_end = area[1] + area[3] - 1
    area_start = np.array([area_x_start, 0, area_z_start])
    area_end = np.array([area_x_end, 0, area_z_end])
    return area_start,area_end

def random_house_size():
    size_x = 100
    while(size_x > 20):
        size_x = 2 + np.random.randint(4,7) * np.random.randint(2,4)
    size_z = 100
    while(size_z > 20 or abs(size_x-size_z) < 4):
        size_z = 2 + np.random.randint(4,7) * np.random.randint(2,4)
    return size_x,size_z


def best_house_location(area_size, house_size):
    area_size_x = area_size[0]
    area_size_z = area_size[1]
    house_size_x = house_size[0]
    house_size_z = house_size[1]
    height_deviations = []

    for x in range(area_size_x - house_size_x + 1):
        height_deviations.append([])
        for z in range(area_size_z - house_size_z + 1):
            height_deviations[x].append(height_deviation([x,z], house_size))

    height_deviations = np.array(height_deviations)
    try:
        # Nonzero in order to avoid water
        min_i, min_j = np.where(height_deviations==np.min(height_deviations[np.nonzero(height_deviations)]))
        minimum = [min_i[0], min_j[0]]
        y_average = height_average(minimum, house_size)
        best_location = np.array([minimum[0], round(y_average), minimum[1]])
    except:
        best_location = None
    return best_location


def height_deviation(start, size):
    avg = height_average(start, size)
    if avg == 0: # Water
        return 0
    dev = 0.0
    for x in range(start[0], start[0] + size[0]):
        for z in range(start[1], start[1] + size[1]):
            dev += (float(heightmap[x,z]) - avg)**2
    return dev


def height_average(start, size):
    count = 0
    sum = 0
    for x in range(start[0], start[0] + size[0]):
        for z in range(start[1], start[1] + size[1]):
            if heightmap[x,z] == 0: # Water
                return 0
            sum += heightmap[x,z]
            count += 1
    avg = sum / count
    return avg


    


if __name__ == '__main__':
    """Generate a village within the target area."""
    print(f"Build area is at position {area[0]}, {area[1]} with size {area[2]}x{area[3]}")
    world = World(location_attempts=10)
    agents: list[Agent] = \
        [
            FarmAgent(world, food_bonus=8, workers=1, size=5), 
            ResidentialAgent(world, population_bonus=3, size=2),
            IndustryAgent(world, production=3, workers=3, income=5, size=4),
            CommerceAgent(world, inventory=2, price=2, workers=2, size=3),
            EntertainmentAgent(world, price=1, workers=1, size=3),
        ]
    simulation = AgentSimulator(agents)
    
    worldSlice = WorldSlice(area)
    area_start, area_end = get_area_vectors(area)
    centre_x = area_start[0] + math.floor(area[2] / 2)
    centre_z = area_start[2] + math.floor(area[3] / 2)
    centre = np.array([centre_x, 5, centre_z])
    # for i in range(30):
    simulation.run(30)
    world.build(centre)
    if USE_BATCHING:
    # we need to send any blocks remaining in the buffer
        interfaceUtils.sendBlocks()
    