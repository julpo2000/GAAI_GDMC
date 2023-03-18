import random

import numpy as np

from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.vector_tools import addY
from gdpc.transform import Transform
from mc.legacy_functions import set_rect_slice
from mc.worldData import WorldData

from agents.world import World
from agents.plot import Plot, BuildingType, Road

from structures import house
from structures.blacksmith.blacksmith import Blacksmith
from structures.boat import Boat
from structures.cellulair_structure.cellulair_test_house import CellTestHouse
from structures.church import Church
from structures.maze import Maze
from structures.build_road import build_road_piece, build_bridge
from structures.markethouse.markethouse import MarketHouse
from structures.extra_lantern import build_extra_lantern
from structures.farms.vinyard import build_vinyard
from structures.farms.wheat_farm import build_agriculture_farm, build_farm_borders
from structures.fishing_platform import build_fishing_platform
from structures.fountain.fountain import build_fountain
from structures.mine_entrance import build_mine_entrance
from structures.park.city_park import build_city_park
from structures.sawmill.sawmill import Sawmill
from structures.marketplace.marketplace import Marketplace
from structures.statue.statue import Statue
from structures.trees.cypres import Cypres
from structures.util import bottomToRoadCenterTransform, get_random_wood_type, fittingRotationCenterTransform, horizontalCenterTransform
from structures.wall import build_wall
from structures.watchtower import build_watchtower
from structures.wheelbarrow import build_wheelbarrow
from structures.well import build_well
from structures.bench import build_bench
from structures.large_boat.large_boat import LargeBoat
from structures.balloon import build_balloon


from city.prepare_build_area import prepare_build_area


def build_city(editor: Editor, world_data: WorldData, world: World):
    print("preparing build area..")
    prepare_build_area(editor, world_data, world)

    # these are all built using local world coordinates relative to build rect
    transform = Transform(addY(world.build_rect.offset, y=0))
    editor.transform.push(transform)

    print("building roads..")
    build_roads(editor, world_data, world)

    # print("building walls..")
    # build_walls(editor, world_data, world)

    print("building houses..")
    build_houses(editor, world_data, world)

    print("building boats..")
    build_boats(editor, world_data, world)

    print("building extra buildings..")
    build_extra_buildings(editor, world_data, world)

    editor.transform.pop(transform)


def get_road_block(road: Road, world: World, enforce_outside_wall_palette: bool = False):
    if not enforce_outside_wall_palette and (road.width >= 4 or np.any(world.walled_in_map.map[tuple(np.transpose(np.array([[point.x, point.y] for road_piece in road.road_pieces for point in road_piece.pixels])))])):
        palettes = road.block_palletes_inside_wall
    else:
        palettes = road.block_palletes_outside_wall
    return [Block(block_name) for block_name in palettes[(road.id - 1) % len(palettes)]]


def build_roads(editor: Editor, world_data: WorldData, world: World, enforce_outside_wall_palette: bool = False):
    # first place normal roads
    for road in world.roads[::-1]:
        road_block = get_road_block(road, world, enforce_outside_wall_palette)
        for roadpiece in road.road_pieces:
            if roadpiece.is_bridge:
                continue
            build_road_piece(editor, world_data, road, roadpiece, road_block)

    # place bridges
    for road in world.roads[::-1]:
        road_block = get_road_block(road, world, enforce_outside_wall_palette)
        for roadpiece in road.road_pieces:
            if roadpiece.is_bridge:
                build_bridge(editor, world_data, road, roadpiece, road_block)


def build_houses(editor: Editor, world_data: WorldData, world: World):
    # for plot in world.plots:
    #     house.build_in_plot(editor, plot.rect, plot.height, plot.door - plot.rect.offset)

    for plot in world.plots:
        structure = None

        if plot.building_type is BuildingType.Industry:
            structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
        elif plot.building_type is BuildingType.Commerce:
            structure = Marketplace() if bool(random.getrandbits(1)) else MarketHouse(world)
        else:
            if random.uniform(0, 1) < 0.34:  # Build cell house
                editor.transform.push(Transform(addY(plot.rect.begin, plot.height)))
                test_house = CellTestHouse(world, world_data, plot)
                test_house.build(editor)
                editor.transform.pop(Transform(addY(plot.rect.begin, plot.height)))
            else: # Build regular house
                used_ground_rect = house.build_in_plot(editor, world, plot)
                # Redefine the plot used by the house, to allow farms to get closer when expanding.
                set_rect_slice(world.plot_map.map, plot.rect,  0)
                set_rect_slice(world.plot_map.map, used_ground_rect, 1)

        if not structure:
            continue

        structure.build(editor, world_data, plot)


def build_walls(editor: Editor, world_data: WorldData, world: World):
    build_wall(editor, world.walls, world_data, world.road_map.map, world)


def build_boats(editor: Editor, world_data: WorldData, world: World):
    for plot in world.water_plots:
        boat = Boat(get_random_wood_type(world_data))

        transform = horizontalCenterTransform(plot.rect, Boat.SIZE, plot.height+1)
        editor.transform.push(transform)
        boat.build(editor)
        editor.transform.pop(transform)


def build_large_boat(editor: Editor, world_data: WorldData, plot: Plot):
    transform = fittingRotationCenterTransform(plot.rect, LargeBoat.SIZE, plot.height-2)
    editor.transform.push(transform)
    large_boat = LargeBoat(world_data)
    large_boat.build(editor, plot)
    editor.transform.pop(transform)


def build_statue(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    statue = Statue(get_random_wood_type(world_data))

    transform = bottomToRoadCenterTransform(plot.rect, world, Statue.SIZE, plot.height, additional_rotation=3)
    editor.transform.push(transform)
    statue.build(editor, world_data)
    editor.transform.pop(transform)


def build_decorative_tree(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    tree = Cypres(get_random_wood_type(world_data))

    transform = fittingRotationCenterTransform(plot.rect, type(tree).SIZE, plot.height)
    editor.transform.push(transform)
    tree.build(editor)
    editor.transform.pop(transform)


def build_extra_buildings(editor: Editor, world_data: WorldData, world: World):
    for plot in world.misc_plots:
        if plot.name == "watchtower":
            build_watchtower(editor, world, plot)

        if plot.name == "statue":
            build_statue(editor, world_data, world, plot)

        if plot.name == "decorative_tree":
            build_decorative_tree(editor, world_data, world, plot)

        if plot.name == "wheat_farm":
            build_agriculture_farm(editor, world_data, world, plot, farm_type="wheat")

        if plot.name == "potato_farm":
            build_agriculture_farm(editor, world_data, world, plot, farm_type="potatoes")

        if plot.name == "beetroot_farm":
            build_agriculture_farm(editor, world_data, world, plot, farm_type="beetroots")

        if plot.name == "vineyard":
            build_vinyard(editor, world_data, plot)

        if plot.name == "animal_farm":
            build_agriculture_farm(editor, world_data, world, plot)

        if plot.name == "fishing_platform":
            build_fishing_platform(editor, world, plot)

        if plot.name == "fountain":
            build_fountain(editor, world_data, plot)

        if plot.name == "church":
            church = Church()
            church.build(editor, plot, world_data)

        if plot.name == "maze":
            maze = Maze()
            maze.build(editor, world_data, world, plot)

        if plot.name =="mine_entrance":
            build_mine_entrance(editor, world_data, world, plot)

        if plot.name == "city_park":
            build_city_park(editor, world_data, world, plot)

        if plot.name == "city_park2":
            build_city_park(editor, world_data, world, plot)

        if plot.name == "extra_lantern":
            build_extra_lantern(editor, world_data, plot)

        if plot.name == "wheelbarrow":
            build_wheelbarrow(editor, world_data, plot)

        if plot.name == "well":
            build_well(editor, world_data, world, plot)

        if plot.name == "bench":
            build_bench(editor, world_data, world, plot)

        if plot.name == "large_boat":
            build_large_boat(editor, world_data, plot)

    for plot in world.misc_plots:
        if plot.name == "balloon":
            build_balloon(editor, world_data, world, plot) # Must be after all other expanding plots!

    build_farm_borders(editor, world_data, world)
