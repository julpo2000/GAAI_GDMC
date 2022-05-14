#!/usr/bin/env python3

from time import sleep
from typing import List

from glm import ivec2, ivec3

from agents.plot import Road
from agents.plot_agent import PlotAgent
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


def generate_blueprint(itf, build_rect, world_data: WorldData,):
    offset = addY(build_rect.offset, y=0)

    world = World(true_world_rect=build_rect, world_data=world_data)
    start_location = world_data.get_best_build_location() - world.road_map.rect.middle

    road_length = Range(10, 20)
    min_road_eval = -0.1
    agents: List[Agent] = [

        RoadSplitterAgent(world, search_radius=road_length, split_distance=100, split_angle=0.2, service_distance=14,
                          road_width=4, start_loc=start_location, minimum_eval=min_road_eval),
        PlotAgent(world, minimal_plot_size=ivec2(10, 10), minimum_eval=-0.1),
    ]

    connector_agent = RoadConnectorAgent(world, min_improvement_factor=3, search_radius=road_length,
                                         minimum_eval=min_road_eval)

    blueprint_simulation = AgentSimulator(agents, connector_agent=connector_agent)
    structure_agents: List[Agent] = [
        
        FarmAgent         (world, food_bonus=8, workers=1, size=5),
        ResidentialAgent  (world, population_bonus=3, size=2),
        IndustryAgent     (world, production=3, workers=3, income=5, size=4),
        CommerceAgent     (world, inventory=2, price=2, workers=2, size=3),
        EntertainmentAgent(world, price=1, workers=1, size=3),
    ]

    structure_simulation = AgentSimulator(structure_agents)

    blueprint_simulation.run(30)
    world.build_roads_layout(itf, Transform(offset))
    # structure_simulation.run(10)
    # world.build(itf, Transform(center))
    itf.sendBufferedBlocks()

    return world


def test_road_a_star(world, world_data):
    area = getBuildArea()
    build_rect = area.toRect()
    start_point = ivec2(1, 1)
    end_point = build_rect.size - ivec2(1, 1)
    AStarAgent = AStarRoadPath(road_map=world.road_map.map, building_map=world.plot_map.map, world_data=world_data, start=start_point, goal=end_point)
    path = AStarAgent.get_path()
    blocks = []

    for pixel in path:
        blocks.append(addY(pixel, y=world_data.heightmap[pixel.x, pixel.y] - 1))

    itf = Interface(buffering=True)
    offset = area.offset
    offset.y = 0
    itf.transform.push(Transform(offset))

    placeList(itf, blocks, Block("cobblestone"))


    itf.transform.pop(Transform(offset))


def test_advanced_road_a_star(world, world_data):
    area = getBuildArea()
    build_rect = area.toRect()
    start_point = ivec2(10, 10)
    end_point = build_rect.size - ivec2(10, 10)
    AStarAgent = AStarRoadPathAdvanced(road_map=world.road_map.map, building_map=world.plot_map.map,
                                       world_data=world_data, start=start_point, goal=end_point, road_width=2,
                                       road_piece_length=10)
    road_pieces = AStarAgent.get_path()
    all_nodes = []
    all_pixels = []
    for piece in road_pieces:
        all_nodes.append(piece.nodes[1])
        all_pixels.append(piece.pixels)

    road = Road(id=100, nodes=all_nodes, pixels=all_pixels, width=2, road_pieces=road_pieces)

    itf = Interface(buffering=True)
    offset = area.offset
    offset.y = 0
    itf.transform.push(Transform(offset))

    locations = road.generate_road_pixel_heights(world_data=world_data, offset=ivec2(0, 0))
    placeList(itf, locations, Block("cobblestone"))

    for px in locations:
        area_air = Area(px + ivec3(0, 1, 0), ivec3(1, 40, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(itf, blocks_to_replace, Block("air"))

    itf.transform.pop(Transform(offset))


def indicate_build_area(itf, build_rect, world_data):
    # places red outline in air around build area for debugging
    height = world_data.get_average_height_in_rect(Rect(offset=ivec2(0, 0), size=build_rect.size)) + 15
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


if __name__ == '__main__':
    # start cProfiler
    profiler = cProfile.Profile()
    profiler.enable()

    # get build area and start build interface
    build_rect = getBuildArea().toRect()
    print(f"Build area: {build_rect}")
    itf = Interface(buffering=True)

    # loading all the chunk data and analyzing world map
    start = time.time()
    world_data = WorldData(build_rect=build_rect, debug_plot=False)
    print(world_data.biomes)
    print(world_data.trees)
    print("Created WorldData of build area in: " + str(time.time() - start) + " seconds.")

    # generating blueprint of city (road and structure placements)
    world = generate_blueprint(itf, build_rect, world_data)
    indicate_build_area(itf, build_rect, world_data)

    # test of A* algorithm going from 1 corner of build area to opposite corner
    print("starting A*, might be kinda slow tbh")
    a_star_start = time.time()
    test_advanced_road_a_star(world, world_data)
    print("A star test path made in: " + str(time.time() - a_star_start) + " seconds.")

    # TODO: use blueprint generated above to place structures

    print("Total time: " + str(time.time() - start) + " seconds")

    # close and safe profiler data
    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats('ncalls').strip_dirs()
    profiler.dump_stats('cprofile/runtime_analysis.prof')


# /setbuildarea ~ 1 ~ ~200 ~40 ~200
# snakeviz src/cprofile/runtime_analysis.prof
