#!/usr/bin/env python3

from time import sleep
from typing import List

from glm import ivec2, ivec3
from agents.road_extender_agent import RoadExtenderAgent
from mc.vectorUtil import Transform, addY, vecString
from mc.interface import Interface, getBuildArea
from mc.worldData import WorldData
from agents.world import World
from agents.agent import Agent
from agents.agent_simulator import AgentSimulator
from agents.commerce_agent import CommerceAgent
from agents.entertainment_agent import EntertainmentAgent
from agents.farm_agent import FarmAgent
from agents.industry_agent import IndustryAgent
from agents.residential_agent import ResidentialAgent
from util.range import Range
import time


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


def generate_streets():
    area = getBuildArea()
    print(f"Build area: {area}")

    itf = Interface(buffering=True)
    # center = addY(area.toRect().middle, y=5)
    offset = area.offset
    offset.y = 5
    world = World(location_attempts=10, true_world_rect=area.toRect())
    agents: List[Agent] = [
        
        RoadExtenderAgent(world, Range(4,12), Range(0.24, 1), start=ivec2(0,0))
    ]
    simulation = AgentSimulator(agents)
    simulation.run(10)
    world.build_roads(itf, Transform(offset))
    itf.sendBufferedBlocks()


if __name__ == '__main__':
    start = time.time()
    test = WorldData(area=getBuildArea(), debug_plot=False)
    print(test.biomes)
    print(test.trees)
    print("Created WorldData of build area in: " + str(time.time() - start) + " seconds.")

    generate_streets()

    print("Total time: " + str(time.time() - start) + " seconds")
