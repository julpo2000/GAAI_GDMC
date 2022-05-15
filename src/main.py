#!/usr/bin/env python3

import os
from time import sleep
from typing import List

from glm import ivec2, ivec3

from agents.plot import Road, RoadPiece
from agents.plot_agent import PlotAgent
from agents.wall_agent import WallAgent
from mc.geometry import placeList, placeRect, placeLine, placeCuboid

from mc.vectorUtil import Transform, addY, vecString, line_to_pixels, Area, Rect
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
from agents.road_splitter_agent import RoadSplitterAgent, RoadExtenderAgent
from agents.road_connector_agent import RoadConnectorAgent
from util.range import Range
import time
import numpy as np
import matplotlib.pyplot as plt
from util.a_star import AStarRoadPath, AStarRoadPathAdvanced
from mc.block import Block
import cProfile
import pstats
from a_star_test_code import test_advanced_road_a_star, test_road_a_star


script_dir = os.path.dirname(os.path.realpath(__file__))


PROFILE_PATH = f"{script_dir}/../cprofile/runtime_analysis.prof"


def generate_blueprint(itf, build_rect, world_data: WorldData):
    offset = addY(build_rect.offset, y=0)

    world = World(build_rect=build_rect, world_data=world_data)
    start_location = world_data.get_best_build_location()

    road_length = Range(15, 30)
    min_road_eval = -0.6
    agents: List[Agent] = [
        RoadSplitterAgent(world, road_length_range=road_length, split_distance=60, split_angle=0.2, service_distance=14,
                          road_width=4, start_loc=start_location, minimum_eval=min_road_eval),
        PlotAgent(world, minimal_plot_size=ivec2(10, 10), minimum_eval=-0.3),
        RoadConnectorAgent(world, min_improvement_factor=3, search_radius=road_length,
                           minimum_eval=min_road_eval),
        # PlotAgent(world, minimal_plot_size=ivec2(10, 10), minimum_eval=-0.3),
        WallAgent(world)
    ]

    blueprint_simulation = AgentSimulator(agents)
    structure_agents: List[Agent] = [

        FarmAgent         (world, food_bonus=8, workers=1, size=5),
        ResidentialAgent  (world, population_bonus=3, size=2),
        IndustryAgent     (world, production=3, workers=3, income=5, size=4),
        CommerceAgent     (world, inventory=2, price=2, workers=2, size=3),
        EntertainmentAgent(world, price=1, workers=1, size=3),
    ]

    structure_simulation = AgentSimulator(structure_agents)

    blueprint_simulation.run(40)
    world.build_roads_layout(itf, Transform(offset))
    # structure_simulation.run(10)
    # world.build(itf, Transform(center))
    itf.sendBufferedBlocks()

    return world


def indicate_build_area(itf: Interface, build_rect: Rect, world_data: WorldData):
    # places red outline in air around build area for debugging
    height = world_data.get_average_height_in_rect(Rect(size=world_data.build_rect.size)) + 15
    print("indicating, build area, height: ", height)

    placeLine(itf, first=ivec3(build_rect.offset.x + 1, height, build_rect.offset.y + 1),
              last=ivec3(build_rect.offset.x + build_rect.size.x - 1, height, build_rect.offset.y + 1), block=Block("red_wool"))
    placeLine(itf, first=ivec3(build_rect.offset.x + build_rect.size.x - 1, height, build_rect.offset.y + 1),
              last=ivec3(build_rect.offset.x + build_rect.size.x - 1, height, build_rect.offset.y + build_rect.size.y - 1), block=Block("red_wool"))
    placeLine(itf, first=ivec3(build_rect.offset.x + build_rect.size.x - 1, height, build_rect.offset.y + build_rect.size.y - 1),
              last=ivec3(build_rect.offset.x + 1, height, build_rect.offset.y + build_rect.size.y - 1), block=Block("red_wool"))
    placeLine(itf, first=ivec3(build_rect.offset.x + 1, height, build_rect.offset.y + build_rect.size.y - 1),
              last=ivec3(build_rect.offset.x + 1, height, build_rect.offset.y + 1), block=Block("red_wool"))

    itf.sendBufferedBlocks()


def main():
    # start cProfiler
    profiler = cProfile.Profile()
    profiler.enable()

    # get build area and start build interface
    build_rect = getBuildArea().toRect()
    print(f"Build area: {build_rect}")
    itf = Interface(buffering=True)

    # The world rect is one block smaller than the build rect, to avoid the build area indication
    # (it messes up some calculations)
    # TODO: remove if we remove the indication
    world_rect = build_rect.eroded(1)

    # loading all the chunk data and analyzing world map
    start = time.time()
    world_data = WorldData(build_rect=world_rect, debug_plot=False)
    print(world_data.biomes)
    print(world_data.trees)
    print("Created WorldData of build area in: " + str(time.time() - start) + " seconds.")

    indicate_build_area(itf, build_rect, world_data)
    # generating blueprint of city (road and structure placements)
    world = generate_blueprint(itf, world_rect, world_data)

    # test of A* algorithm going from 1 corner of build area to opposite corner
    # print("starting A*, might be kinda slow tbh")
    # a_star_start = time.time()
    # # test_advanced_road_a_star(world, world_data)
    # test_road_a_star(world, world_data, width=3, avoid_roads=True)
    # print("A star test path made in: " + str(time.time() - a_star_start) + " seconds.")

    # TODO: use blueprint generated above to place structures

    print("Total time: " + str(time.time() - start) + " seconds")

    # close and safe profiler data
    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats('ncalls').strip_dirs()
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    profiler.dump_stats(PROFILE_PATH)


if __name__ == '__main__':
    main()


# /setbuildarea ~ 1 ~ ~200 ~40 ~200
# snakeviz cprofile/runtime_analysis.prof
