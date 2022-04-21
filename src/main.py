#!/usr/bin/env python3

from time import sleep
from typing import List

from mc.vectorUtil import Transform, addY, vecString
from mc.interface import Interface, getBuildArea

from agents.world import World
from agents.agent import Agent
from agents.agent_simulator import AgentSimulator
from agents.commerce_agent import CommerceAgent
from agents.entertainment_agent import EntertainmentAgent
from agents.farm_agent import FarmAgent
from agents.industry_agent import IndustryAgent
from agents.residential_agent import ResidentialAgent


# TODO: Arthur note: The commented out code is not used at all, so I didn't bother refactoring it

# heightmap = []


# def random_house_size():
#     size_x = 100
#     while(size_x > 20):
#         size_x = 2 + np.random.randint(4,7) * np.random.randint(2,4)
#     size_z = 100
#     while(size_z > 20 or abs(size_x-size_z) < 4):
#         size_z = 2 + np.random.randint(4,7) * np.random.randint(2,4)
#     return size_x,size_z


# def best_house_location(area_size, house_size):
#     area_size_x = area_size[0]
#     area_size_z = area_size[1]
#     house_size_x = house_size[0]
#     house_size_z = house_size[1]
#     height_deviations = []

#     for x in range(area_size_x - house_size_x + 1):
#         height_deviations.append([])
#         for z in range(area_size_z - house_size_z + 1):
#             height_deviations[x].append(height_deviation([x,z], house_size))

#     height_deviations = np.array(height_deviations)
#     try:
#         # Nonzero in order to avoid water
#         min_i, min_j = np.where(height_deviations==np.min(height_deviations[np.nonzero(height_deviations)]))
#         minimum = [min_i[0], min_j[0]]
#         y_average = height_average(minimum, house_size)
#         best_location = np.array([minimum[0], round(y_average), minimum[1]])
#     except:
#         best_location = None
#     return best_location


# def height_deviation(start, size):
#     avg = height_average(start, size)
#     if avg == 0: # Water
#         return 0
#     dev = 0.0
#     for x in range(start[0], start[0] + size[0]):
#         for z in range(start[1], start[1] + size[1]):
#             dev += (float(heightmap[x,z]) - avg)**2
#     return dev


# def height_average(start, size):
#     count = 0
#     sum = 0
#     for x in range(start[0], start[0] + size[0]):
#         for z in range(start[1], start[1] + size[1]):
#             if heightmap[x,z] == 0: # Water
#                 return 0
#             sum += heightmap[x,z]
#             count += 1
#     avg = sum / count
#     return avg



def main():
    """Generate a village within the target area."""

    area = getBuildArea()
    print(f"Build area: {area}")

    itf = Interface(buffering=True)
    center = addY(area.toRect().middle, y=5)

    world = World(location_attempts=10)
    agents: List[Agent] = [
        
        FarmAgent         (world, food_bonus=8, workers=1, size=5),
        ResidentialAgent  (world, population_bonus=3, size=2),
        IndustryAgent     (world, production=3, workers=3, income=5, size=4),
        CommerceAgent     (world, inventory=2, price=2, workers=2, size=3),
        EntertainmentAgent(world, price=1, workers=1, size=3),
    ]
    simulation = AgentSimulator(agents)
    simulation.run(25)
    world.build(itf, Transform(center))
    itf.sendBufferedBlocks()
    sleep(5)
    simulation.run(25)
    world.build(itf, Transform(center))
    itf.sendBufferedBlocks()


if __name__ == '__main__':
    main()
