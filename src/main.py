#!/usr/bin/env python3

from typing import List, Optional
from copy import deepcopy
import random
import time
import sys
import os
import argparse
import cProfile

import numpy as np
import matplotlib.pyplot as plt

import requests
from glm import ivec2

from util.util import eprint
from util.range import Range

try:
    from gdpc.vector_tools import addY, Rect
    from gdpc.transform import Transform
    from gdpc.block import Block
    from gdpc.editor import Editor
    from gdpc.geometry import placeRectOutline
    from mc.worldData import WorldData

    from agents.world import World
    from agents.agent import Agent
    from agents.agent_simulator import AgentSimulator
    from agents.road_splitter_agent import RoadSplitterAgent
    from agents.road_connector_agent import RoadConnectorAgent
    from agents.road_special_agent import RoadSpecialAgent
    from agents.plot_agent import PlotAgent
    from agents.water_plot_agent import WaterPlotAgent
    from agents.misc_plot_agent import MiscPlotAgent, MiscPlotSettings
    from agents.misc_plot_evals import watchtower_eval, near_normal_plot_eval, extra_lantern_eval
    from agents.wall_agent import WallAgent, best_wall_step
    from agents.structure.commerce_agent import CommerceAgent
    from agents.structure.industry_agent import IndustryAgent
    from agents.structure.residential_agent import ResidentialAgent
    from agents.inter_city_road import inter_city_road

    from chronicle.chronicle import Chronicle

    from structures.church import Church
    from structures.statue.statue import Statue
    from structures.trees.cypres import Cypres
    from structures.wheelbarrow import WHEELBARROW_DOOR_X, WHEELBARROW_SIZE
    from structures.well import WELL_SIZE
    from structures.bench import BENCH_SIZE
    from structures.balloon import BALLOON_SIZE
    from structures.large_boat.large_boat import LargeBoat

    from city.build_city import build_city, build_roads
    from city.prepare_build_area import remove_surface_lava, bulldoze_and_replace_tree_removal

except requests.ConnectionError: # pylint: disable=broad-except
    eprint(                                                                     # <- 72'th character
        "ERROR: Could not establish a connection with the Minecraft GDMC mod.\n" +
        "To use this program, make sure you have world open in a Minecraft\n" +
        "version with the GDMC mod installed. At the time of writing (June 2022),\n" +
        "you can find installation instructions for the GDMC mod at the following\n" +
        "address:\n" +
        "https://github.com/nilsgawlik/gdmc_http_interface/wiki/Installation"
    )
    sys.exit(1)


####################################################################################################


script_dir = os.path.dirname(os.path.realpath(__file__))

PROFILE_PATH = os.path.normpath(f"{script_dir}/../cprofile/runtime_analysis.prof")

SIMULATION_STEPS_BLUEPRINT_DEFAULT = 10
SIMULATION_STEPS_STRUCTURE         = 10


####################################################################################################


def get_arguments():
    parser = argparse.ArgumentParser(
        description="Builds a city in Minecraft!"
    )
    parser.add_argument(
        "-s", "--steps", type=int, default=SIMULATION_STEPS_BLUEPRINT_DEFAULT,
        help = "Number of steps to run the blueprint simulatior (default %(default)s)"
    )
    parser.add_argument(
        "-i", "--indicators", action="store_true",
        help = "Place debug outline indicators around certain areas"
    )
    parser.add_argument(
        "-b", "--blueprint", action="store_true",
        help = "Build the blueprint of the city, rather than the actual city"
    )
    parser.add_argument(
        "--multithreaded-building", action="store_true",
        help = "Use multithreading to perform block buffer flushes asynchronously. On some machines, this can significantly speed up the building process, but glitches may occur due to blocks being placed out of order."
    )
    parser.add_argument(
        "-p", "--profile", action="store_true",
        help = "Profile the code with cProfile"
    )
    return parser.parse_args()


def generate_blueprint(editor: Editor, build_rect: Rect, world_data: WorldData, sim_steps_blueprint: int):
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
        RoadSpecialAgent(world, min(10, wall_step-2), extension_range=road_length, max_exploration_distance=150, min_exploration_distance=50,
                         minimum_eval=min_road_eval),
        RoadConnectorAgent(world, min_improvement_factor=3, search_radius=road_length,
                           minimum_eval=min_road_eval),

        # church, very important placed just before wall would be place, able to bulldoze other building for ideal spot
        MiscPlotAgent(world, wall_step, MiscPlotSettings(name="church",
                      size=Church().size(), start_step=wall_step, max_plots=1,
                      max_slope=0.2, max_distance_from_road=2, critically_important=True, doorX=(Church().size().x+1)//2)),

        # general plots on road used for residential, commercial and industry
        # NOTE: 13x13 is the minimum size for a house with interior dimensions greater than 1 in
        # each axis. To allow houses with interior dimensions of 1, set this to (at least) 9x9.
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-1),
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-2),
        PlotAgent(world, minimal_plot_size=ivec2(13, 13), minimum_eval=-2),

        # wall agent places wall around all the plots built before wall_step
        WallAgent(world, wall_step),

        # little boats
        WaterPlotAgent(world, wall_step+7, exact_plot_size=ivec2(5, 8)),

        # big mostly pre-build structures placed just after wall_step
        MiscPlotAgent(world, wall_step, MiscPlotSettings("watchtower",
                      size=ivec2(9,9), start_step=wall_step + 1, max_plots=random.randint(3,4),
                      outside_wall_only=True, edge_margin=1, max_slope=0.2, max_distance_from_road=200,
                      custom_eval_func=watchtower_eval, slope_weight=None)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("large_boat",
                      size=LargeBoat.SIZE + ivec2(8,8), start_step=wall_step, every_n_steps=5, max_plots=1,
                      water_only=True, max_distance_from_road=300, critically_important=True)),
        MiscPlotAgent(world, wall_step+6, MiscPlotSettings("fishing_platform",
                      size=ivec2(30,30), start_step=wall_step, every_n_steps=5, max_plots=1,
                      water_only=True, max_distance_from_road=200)),

        # farms, placed on flat-ish area 20 steps after wall placement, mostly place wheat
        MiscPlotAgent(world, wall_step, MiscPlotSettings("wheat_farm",
                      size=ivec2(24,24), start_step=wall_step + 16, every_n_steps=2,
                      outside_wall_only=True, edge_margin=5, max_slope=0.1, max_distance_from_road=100)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("wheat_farm",
                      size=ivec2(24,12), start_step=wall_step + 16, every_n_steps=3,
                      outside_wall_only=True, edge_margin=5, max_slope=0.1, max_distance_from_road=100)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("potato_farm",
                      size=ivec2(24,12), start_step=wall_step + 16, every_n_steps=3,
                      outside_wall_only=True, edge_margin=5, max_slope=0.1, max_distance_from_road=100)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("beetroot_farm",
                      size=ivec2(12,12), start_step=wall_step + 16, every_n_steps=3,
                      outside_wall_only=True, edge_margin=5, max_slope=0.1, max_distance_from_road=100)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("vineyard",
                      size=ivec2(25,13), start_step=wall_step + 16, every_n_steps=1,
                      outside_wall_only=True, max_slope=0.04, max_distance_from_road=100)),

        # maze
        MiscPlotAgent(world, wall_step, MiscPlotSettings("maze",
                      size=ivec2(17,17), start_step=wall_step + 2, every_n_steps=1, max_plots=1,
                      outside_wall_only=True, edge_margin=5, max_slope=0.1, max_distance_from_road=12)),

        # balloon
        MiscPlotAgent(world, wall_step, MiscPlotSettings("balloon",
                      size=BALLOON_SIZE, start_step=wall_step + 1, every_n_steps=10, max_plots=random.randint(1, wall_step//16 + 1),
                      outside_wall_only=True, edge_margin=30, max_slope=0.1, max_distance_from_road=50, distance_to_own_kind_min=20, distance_to_own_kind_weight=0.5)),

        # Trees
    ] + 3 * [ # Clearly this is good coding style
        MiscPlotAgent(world, wall_step, MiscPlotSettings("decorative_tree",
                      size=Cypres.SIZE, start_step=max(wall_step+5, sim_steps_blueprint-int(1.85*wall_step+3)), every_n_steps=1,
                      max_distance_from_road=10, slope_weight=None, max_slope=.35, custom_eval_func=near_normal_plot_eval)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("decorative_tree",
                      size=Cypres.SIZE, start_step=max(wall_step+5, sim_steps_blueprint-int(1.85*wall_step-2)), every_n_steps=1,
                      max_distance_from_road=5, slope_weight=None, max_slope=.35)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("decorative_tree",
                      size=Cypres.SIZE, start_step=max(wall_step+5, sim_steps_blueprint-int(1.85*wall_step)), every_n_steps=1,
                      inside_wall_only=True, max_distance_from_road=50, slope_weight=None, max_slope=.35)),
    ] + [

        # smaller decorative pieces
        MiscPlotAgent(world, wall_step, MiscPlotSettings("statue",
                      size=Statue.SIZE+1, start_step=wall_step, every_n_steps=5, max_plots=wall_step//16 + 3,
                      inside_wall_only=True, flat_only=True, max_distance_from_road=4)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("fountain",
                      size=ivec2(7,7), start_step=wall_step + 1, every_n_steps=5, max_plots=wall_step//16 + 1,
                      inside_wall_only=True, flat_only=True, max_distance_from_road=5, distance_to_own_kind_min=15, distance_to_own_kind_weight=0.0005)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("city_park",
                      size=ivec2(15,10), start_step=wall_step + 5, every_n_steps=2, max_plots=wall_step//8 + 3,
                      inside_wall_only=True, edge_margin=4, max_distance_from_road=12)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("city_park2",
                      size=ivec2(15,15), start_step=wall_step + 20, every_n_steps=4, max_plots=wall_step//8 + 4,
                      outside_wall_only=True, edge_margin=4, max_slope=0.1, max_distance_from_road=3)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("extra_lantern",
                      size=ivec2(3,3), start_step=wall_step + 25, every_n_steps=1,
                      max_distance_from_road=25, custom_eval_func=extra_lantern_eval, slope_weight=None, max_slope=.1)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("mine_entrance",
                      size=ivec2(7,7), start_step=wall_step + 3, every_n_steps=5, max_plots=wall_step//8 + 2,
                      outside_wall_only=True, flat_only=True, max_distance_from_road=20, distance_to_own_kind_weight=0.0003)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("wheelbarrow",
                      size=WHEELBARROW_SIZE, start_step=wall_step + 2, every_n_steps=3, max_plots=wall_step//2 + 4,
                      max_distance_from_road=1, flat_only=True, distance_to_own_kind_weight=0.0002, doorX=WHEELBARROW_DOOR_X)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("well",
                      size=WELL_SIZE, start_step=wall_step + 4, every_n_steps=8, max_plots=wall_step//8 + 2,
                      max_distance_from_road=8, edge_margin=5, flat_only=True, distance_to_own_kind_min=20, distance_to_own_kind_weight=0.0005)),
        MiscPlotAgent(world, wall_step, MiscPlotSettings("bench",
                      size=BENCH_SIZE, start_step=wall_step + 4, every_n_steps=4, max_plots=wall_step//4 + 2,
                      inside_wall_only=True, max_distance_from_road=4, road_horizontal_only=True, flat_only=True, distance_to_own_kind_weight=0.0002)),
    ]
    blueprint_simulation = AgentSimulator(agents)
    structure_agents: List[Agent] = [
        ResidentialAgent  (world, population_bonus=2),
        IndustryAgent     (world, production=4, workers=4, income=5),
        CommerceAgent     (world, inventory=2, price=2, workers=2)
    ]
    structure_simulation = AgentSimulator(structure_agents)

    print("Starting blueprint agent simulation..")
    blueprint_simulation.run(sim_steps_blueprint)
    # plot_city_blueprint(world)

    print("Starting structure agent simulation..")
    structure_simulation.run(SIMULATION_STEPS_STRUCTURE)
    time.sleep(0.1)
    print("agents are done simulating..")

    return world


def plot_city_blueprint(world):
    blueprint = np.ones_like(world.plot_map.map, dtype=np.float64)

    blueprint += world.world_data.slope_map * 3
    blueprint -= world.world_data.water_map * 2
    blueprint += world.road_map.map * 7
    blueprint += world.plot_map.map * 4
    blueprint += world.wall_map.map * 10
    blueprint = np.clip(blueprint, 0, 13)

    plt.imshow(blueprint)
    plt.show()


def indicate_build_area(editor: Editor, build_rect: Rect, world_data: Optional[WorldData] = None, block_name="red_wool"):
    """ places an outline in the air around [build_rect] (for debugging) """
    transform = Transform(addY(build_rect.offset, y=0))
    editor.transform.push(transform)

    if world_data:
        height = world_data.get_average_height_in_rect(Rect(size=world_data.build_rect.size)) + 15
    else:
        height = 115
    print(f"indicating build area, height: {height}")
    block = Block(block_name)
    placeRectOutline(editor, Rect(size=build_rect.size), y=height, block=block)

    editor.transform.pop(transform)
    editor.flushBuffer()


def create_city(editor: Editor, build_rect: Rect, sim_steps_blueprint: int, place_indicator: bool = False, blueprint: bool = False):
    t = deepcopy(editor.transform)
    editor.transform = Transform()

    # If we place the build area indicator, we make the world rect one block smaller to avoid
    # some strange interactions.
    world_rect = build_rect.eroded(1) if place_indicator else build_rect

    start = time.time()

    # loading all the chunk data and analyzing world map
    print("Gathering WorldData..")
    world_data = WorldData(build_rect=world_rect, debug_plot=False)
    print(world_data.biomes)
    print(world_data.wood_types)
    print(f"Created WorldData of build area in {time.time() - start} seconds.")

    # make sure we remove lava ASAP to prevent fire from spreading
    print("Removing surface lava and fire..")
    remove_surface_lava(editor, world_data)

    # make big red square around build area
    if place_indicator:
        indicate_build_area(editor, build_rect, world_data)

    # generating blueprint of city (road and structure placements)
    world = generate_blueprint(editor, world_rect, world_data, sim_steps_blueprint)

    # Give the player the chronicle
    generate_chronicle(world)

    # Build the city!
    if blueprint:
        world.build_debug_blueprint(editor)
    else:
        # build everything :)
        build_city(editor, world_data, world)



    editor.flushBuffer()

    if editor.multithreading:
        print("Awaiting Buffer Flushes..")
    editor.awaitBufferFlushes() # Do it anyway, just in case.

    editor.transform = t

    print(f"City Generation Total time: {time.time() - start} seconds")
    return world

def generate_chronicle(world: World):
    book = Chronicle(world)
    nbt = book.generate()
    World.chronicle = nbt
    Editor().runCommand(f"give @a written_book{nbt}")


def split_build_area(build_rect: Rect):
    if max(build_rect.size) > 599:
        print("Large build area detected..")
        size = build_rect.size / 2
        margin = max(build_rect.size) // 15
        all_four_quadrants = [
            Rect(offset=build_rect.offset, size=size - margin),
            Rect(offset=build_rect.offset+size + margin - 1, size=size - margin),
            Rect(offset=build_rect.offset + ivec2(size.x + margin - 1, 0), size=size - margin),
            Rect(offset=build_rect.offset + ivec2(0, size.y + margin - 1), size=size - margin)
        ]
        amount_of_towns = 2 if build_rect.area < 400000 else 3
        return random.sample(all_four_quadrants, amount_of_towns)
    return [build_rect]


def main():
    args = get_arguments()

    # start cProfiler
    if args.profile:
        profiler = cProfile.Profile()
        profiler.enable()

    start = time.time()

    editor = Editor(buffering=True, multithreading=args.multithreaded_building)

    # get build area
    build_rect = Editor().getBuildArea().toRect()
    print(f"Build area: {build_rect}")

    rects = split_build_area(build_rect)

    if len(rects) > 1:
        print(f"Building {len(rects)} towns.")
        if args.indicators:
            # just for indicating complete build area when building multiple towns
            indicate_build_area(editor, build_rect, block_name="yellow_wool")

    cities = []
    for rect in rects:
        world = create_city(editor, rect, args.steps, args.indicators, args.blueprint)
        cities.append(world)

    if len(rects) > 1:
        world, world_data, tree_removal_mask = inter_city_road(cities, build_rect)
        bulldoze_and_replace_tree_removal(editor, world_data, world, tree_removal_mask=tree_removal_mask)
        transform = Transform(addY(world.build_rect.offset, y=0))
        editor.transform.push(transform)
        build_roads(editor, world_data, world, enforce_outside_wall_palette=True)
        editor.transform.pop(transform)
        print("Complete Generation Total time: " + str(time.time() - start) + " seconds")

    # close and safe profiler data
    if args.profile:
        profiler.disable()
        os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
        profiler.dump_stats(PROFILE_PATH)
        eprint(f"Profiler data stored at {PROFILE_PATH}")


if __name__ == '__main__':
    main()


# /setbuildarea ~ 0 ~ ~300 ~200 ~300
# /setbuildarea ~-128 0 ~-128 ~128 255 ~128
# /setbuildarea ~-216 0 ~-216 ~216 255 ~216
# /setbuildarea ~-500 0 ~-500 ~500 255 ~500
# snakeviz cprofile/runtime_analysis.prof
