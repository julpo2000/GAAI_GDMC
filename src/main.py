#!/usr/bin/env python3

from typing import List, Optional
import random
import time
import os
import argparse
import cProfile

from glm import ivec2

from util.util import eprint
from util.range import Range

from mc.vectorUtil import Transform, addY, Rect
from mc.block import Block
from mc.interface import Interface, getBuildArea
from mc.geometry import placeRectOutline
from mc.worldData import WorldData

from agents.road_util import connect_plots_to_roads
from agents.custom_plot_evals import watchtower_eval, decorative_tree_eval, place_close_to_own_kind_eval, extra_lantern_eval
from agents.wall_agent import WallAgent, best_wall_step
from agents.misc_buildings_plot_agent import MiscBuildingsPlotAgent
from agents.plot_agent import PlotAgent
from agents.road_special_agent import RoadSpecialAgent
from agents.water_plot_agent import WaterPlotAgent
from agents.world import World
from agents.agent import Agent
from agents.agent_simulator import AgentSimulator
from agents.commerce_agent import CommerceAgent
from agents.entertainment_agent import EntertainmentAgent
from agents.industry_agent import IndustryAgent
from agents.residential_agent import ResidentialAgent
from agents.road_splitter_agent import RoadSplitterAgent
from agents.road_connector_agent import RoadConnectorAgent

from structures.church import Church
from structures.statue.statue import Statue
from structures.trees.cypres import Cypres

from build_city import build_city
from prepare_build_area import remove_surface_lava


####################################################################################################


script_dir = os.path.dirname(os.path.realpath(__file__))

PROFILE_PATH = f"{script_dir}/../cprofile/runtime_analysis.prof"

SIMULATION_STEPS_BLUEPRINT_DEFAULT = 60
SIMULATION_STEPS_STRUCTURE         = 60


####################################################################################################


def get_arguments():
    parser = argparse.ArgumentParser(
        description="Builds a city in minecraft!"
    )
    parser.add_argument(
        "-s", "--steps", type=int, default=SIMULATION_STEPS_BLUEPRINT_DEFAULT,
        help = "Number of steps to run the blueprint simulatior (default %(default)s)"
    )
    parser.add_argument(
        "-b", "--blueprint", action="store_true",
        help = "Build the blueprint of the city, rather than the actual city"
    )
    parser.add_argument(
        "--no-multithreading", action="store_true",
        help = "Disable multithreaded block buffer flushing"
    )
    return parser.parse_args()


def generate_blueprint(itf: Interface, build_rect: Rect, world_data: WorldData, sim_steps_blueprint: int):
    world = World(build_rect=build_rect, world_data=world_data)
    start_location = world_data.get_best_build_location()

    road_length = Range(20, 30)
    min_road_eval = -1
    wall_step = best_wall_step(build_rect)
    eprint(f"Will build wall at step {wall_step}")

    agents: List[Agent] = [
        # road agents
        RoadSplitterAgent(world, road_length_range=road_length, split_distance=60, split_angle=0.2, service_distance=20,
                          road_width=4, start_loc=start_location, minimum_eval=min_road_eval),
        RoadSpecialAgent(world, min(10, wall_step-1), extension_range=road_length, max_exploration_distance=150, min_exploration_distance=50,
                         minimum_eval=min_road_eval),
        RoadConnectorAgent(world, min_improvement_factor=3, search_radius=road_length,
                           minimum_eval=min_road_eval),

        # church, very important placed just before wall would be place, able to bulldoze other building for ideal spot
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=Church().size(), plot_name="church", start_step=wall_step,
                               every_n_steps=1, max_buildings=1, min_slope_eval = -0.2,
                               critical_importance=True, max_distance_from_road=2, doorX=(Church().size().x+1)//2),

        # general plots on road used for residential, commercial and industry
        # NOTE: 13x13 is the minimum size for a house with interior dimensions greater than 1 in
        # each axis. To allow houses with interior dimensions of 1, set this to (at least) 9x9.
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-1),
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-2),
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-2),

        # wall agent places wall around all the plots built before wall_step
        WallAgent(world, wall_step),

        # little boats
        WaterPlotAgent(world, wall_step, exact_plot_size=ivec2(5, 8)),

        # big mostly pre-build structures placed just after wall_step
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(9, 9), plot_name="watchtower", start_step=wall_step + 1,
                               every_n_steps=1, inside_wall_only=False, outside_wall_only=True, max_buildings=4,
                               min_slope_eval=-0.2, custom_eval_func=watchtower_eval, max_distance_from_road=200),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(50, 50), plot_name="fishing_platform", start_step=wall_step,
                               every_n_steps=5, water_only=True, max_buildings=1, max_distance_from_road=200),

        # farms, placed on flat-ish area 20 steps after wall placement, mostly place wheat
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(20, 10), plot_name="vineyard", start_step=wall_step + 16,
                               every_n_steps=3, outside_wall_only=True, min_slope_eval=-0.1,
                               custom_eval_func=place_close_to_own_kind_eval),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(20, 20), plot_name="wheat_farm", start_step=wall_step + 16,
                               every_n_steps=2, outside_wall_only=True, min_slope_eval=-0.1,
                               custom_eval_func=place_close_to_own_kind_eval),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(20, 10), plot_name="wheat_farm", start_step=wall_step + 16,
                               every_n_steps=3, outside_wall_only=True, min_slope_eval=-0.1,
                               custom_eval_func=place_close_to_own_kind_eval),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(20, 10), plot_name="potato_farm", start_step=wall_step + 16,
                               every_n_steps=3, outside_wall_only=True, min_slope_eval=-0.1,
                               custom_eval_func=place_close_to_own_kind_eval),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(10, 10), plot_name="beetroot_farm", start_step=wall_step + 16,
                               every_n_steps=3, outside_wall_only=True, min_slope_eval=-0.1,
                               custom_eval_func=place_close_to_own_kind_eval),

        # maze
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(17, 17), plot_name="maze", start_step=wall_step + 2,
                               every_n_steps=1, outside_wall_only=True, min_slope_eval=-0.1, max_buildings=1, max_distance_from_road=12),

        # smaller decorative pieces
        # todo change to normal numbers
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(7, 7), plot_name="mine_entrance", start_step=wall_step + 3,
                               every_n_steps=5, max_buildings=2, outside_wall_only=True, flat_only=True,
                               max_distance_from_road=20),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(7, 7), plot_name="fountain", start_step=wall_step + 1,
                               every_n_steps=10, max_buildings=2, inside_wall_only=True, flat_only=True,
                               max_distance_from_road=4),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=Statue.SIZE+1, plot_name="statue", start_step=wall_step,
                               every_n_steps=5, inside_wall_only=True, outside_wall_only=False, flat_only=True,
                               max_buildings=3, max_distance_from_road=4),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=Cypres.SIZE, plot_name="decorative_tree",
                               start_step=wall_step + 5, every_n_steps=1, custom_eval_func=decorative_tree_eval,
                               max_distance_from_road=10),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=Cypres.SIZE, plot_name="decorative_tree",
                               start_step=max(wall_step+5, sim_steps_blueprint-(3*wall_step+5)), every_n_steps=1,
                               max_distance_from_road=50, inside_wall_only=True),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(15, 10), plot_name="city_park",
                               start_step=wall_step + 1, every_n_steps=2, inside_wall_only=True, min_slope_eval=-0.1,
                               max_buildings=3, max_distance_from_road=10),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(15, 15), plot_name="city_park2",
                               start_step=wall_step + 20, every_n_steps=4, outside_wall_only=True, min_slope_eval=-0.1,
                               max_buildings=4, max_distance_from_road=3),
        MiscBuildingsPlotAgent(world, wall_step, exact_plot_size=ivec2(3, 3), plot_name="extra_lantern",
                               start_step=wall_step + 25, every_n_steps=1, custom_eval_func=extra_lantern_eval,
                               max_distance_from_road=25),
    ]
    blueprint_simulation = AgentSimulator(agents)

    structure_agents: List[Agent] = [
        ResidentialAgent  (world, population_bonus=3, size=2),
        IndustryAgent     (world, production=5, workers=3, income=5, size=4),
        CommerceAgent     (world, inventory=2, price=2, workers=2, size=3),
        EntertainmentAgent(world, price=1, workers=1, size=3),

    ]
    structure_simulation = AgentSimulator(structure_agents)

    print("Starting blueprint agent simulation..")
    blueprint_simulation.run(sim_steps_blueprint)
    connect_plots_to_roads(world)

    print("Starting structure agent simulation..")
    structure_simulation.run(SIMULATION_STEPS_STRUCTURE)
    time.sleep(0.1)
    print("agents are done simulating..")

    return world


def indicate_build_area(itf: Interface, build_rect: Rect, world_data: Optional[WorldData] = None, block_name="red_wool"):
    # places red outline in air around build area for debugging
    transform = Transform(addY(build_rect.offset, y=0))
    itf.transform.push(transform)
    if world_data:
        height = world_data.get_average_height_in_rect(Rect(size=world_data.build_rect.size)) + 15
    else:
        height = 115
    print("indicating, build area, height: ", height)
    block = Block(block_name)
    placeRectOutline(itf, Rect(size=build_rect.size), y=height, block=block)

    itf.transform.pop(transform)
    itf.sendBufferedBlocks()


def create_city(build_rect: Rect, sim_steps_blueprint: int, multithreading: bool = False, blueprint: bool = False):
    itf = Interface(buffering = True, multithreading = multithreading, transform=Transform())

    # The world rect is one block smaller than the build rect, to avoid the build area indication
    # (it messes up some calculations)
    # TODO: remove if we remove the indication
    world_rect = build_rect.eroded(1)

    # loading all the chunk data and analyzing world map
    start = time.time()
    print("Gathering WorldData..")
    world_data = WorldData(build_rect=world_rect, debug_plot=False)
    print(world_data.biomes)
    print(world_data.wood_types)
    print("Created WorldData of build area in: " + str(time.time() - start) + " seconds.")

    # make sure we remove lava ASAP to prevent fire from spreading
    print("Removing surface lava and fire..")
    remove_surface_lava(itf, world_data)

    # make big red square around build area
    indicate_build_area(itf, build_rect, world_data)

    # generating blueprint of city (road and structure placements)
    world = generate_blueprint(itf, world_rect, world_data, sim_steps_blueprint)

    # Build the city!
    if blueprint:
        world.build_debug_blueprint(itf)
    else:
        # build everything :)
        build_city(itf, world_data, world)

    print("Awaiting Buffer Flushes..")
    itf.sendBufferedBlocks()
    itf.awaitBufferFlushes()

    print("City Generation Total time: " + str(time.time() - start) + " seconds")


def split_build_area(build_rect: Rect):
    if max(build_rect.size) > 600:
        size = build_rect.size / 2
        margin = max(build_rect.size) // 15
        all_four_quadrants = [
            Rect(offset=build_rect.offset, size=size - margin),
            Rect(offset=build_rect.offset+size + margin - 1, size=size - margin),
            Rect(offset=build_rect.offset + ivec2(size.x + margin - 1, 0), size=size - margin),
            Rect(offset=build_rect.offset + ivec2(0, size.y + margin - 1), size=size - margin)
        ]
        return random.sample(all_four_quadrants, 3)
    return [build_rect]


def main():
    args = get_arguments()

    # start cProfiler
    profiler = cProfile.Profile()
    profiler.enable()

    start = time.time()

    # get build area
    build_rect = getBuildArea().toRect()
    print(f"Build area: {build_rect}")

    rects = split_build_area(build_rect)

    if len(rects) > 1:
        # just for indicating complete build area when building multiple towns
        itf = Interface(buffering=True, multithreading=True, transform=Transform())
        indicate_build_area(itf, build_rect, block_name="yellow_wool")
        print("Building ", len(rects), " town(s).")

    for rect in rects:
        create_city(rect, args.steps, not args.no_multithreading, args.blueprint)

    if len(rects) > 1:
        print("Complete Generation Total time: " + str(time.time() - start) + " seconds")

    # close and safe profiler data
    profiler.disable()
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    profiler.dump_stats(PROFILE_PATH)


if __name__ == '__main__':
    main()


# /setbuildarea ~ 0 ~ ~300 ~60 ~300
# /setbuildarea ~-128 0 ~-128 ~128 255 ~128
# /setbuildarea ~-216 0 ~-216 ~216 255 ~216
# /setbuildarea ~-500 0 ~-500 ~500 255 ~500
# snakeviz cprofile/runtime_analysis.prof
