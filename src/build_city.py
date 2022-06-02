import random
import numpy as np
from glm import ivec2

import numpy as np

from mc.block import Block
from mc.geometry import placeArea, placeLine, placeRect
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, set_rect_slice, to_basis_vector, sum_of_rect
from mc.worldData import WorldData

from agents.world import World
from agents.building import Building

from structures import house
from structures.blacksmith.blacksmith import Blacksmith
from structures.boat import Boat
from structures.church import Church
from structures.maze import Maze
from structures.build_road import build_road_piece, build_bridge
from structures.cell_house.cell_house import CellHouse
from structures.extra_lantern import build_extra_lantern
from structures.farm import Farm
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
from structures.util import get_random_wood_type, toFittingRotationCenterTransform, toHorizontalCenterTransform, toRotationCenterTransform
from structures.wall import build_wall
from structures.watchtower import build_watchtower

from prepare_build_area import prepare_build_area



def build_city(itf: Interface, world_data: WorldData, world: World):
    print("preparing build area..")
    prepare_build_area(itf, world_data, world)

    # these are all built using local world coordinates relative to build rect
    transform = Transform(addY(world.build_rect.offset, y=0))
    itf.transform.push(transform)

    print("building roads..")
    build_roads(itf, world_data, world)

    print("building walls..")
    build_walls(itf, world_data, world)

    print("building houses..")
    build_houses(itf, world_data, world)

    print("building boats..")
    build_boats(itf, world_data, world)

    print("building extra buildings..")
    build_extra_buildings(itf, world_data, world)

    itf.transform.pop(transform)


def build_roads(itf: Interface, world_data: WorldData, world: World):
    # first place normal roads
    for road in world.roads:
        for roadpiece in road.road_pieces:
            if roadpiece.is_bridge:
                continue
            build_road_piece(itf, world_data, road, roadpiece)

    # place bridges
    for road in world.roads:
        for roadpiece in road.road_pieces:
            if roadpiece.is_bridge:
                build_bridge(itf, world_data, road, roadpiece)


def build_houses(itf: Interface, world_data: WorldData, world: World):
    # for plot in world.plots:
    #     house.build_in_plot(itf, plot.rect, plot.height, plot.door - plot.rect.offset)

    for build in world.buildings:
        structure = None

        if build.type is Building.Type.Industry:
            structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
        elif build.type is Building.Type.Commerce:
            structure = Marketplace() if bool(random.getrandbits(1)) else CellHouse()
        else:
            used_ground_rect = house.build_in_plot(itf, world_data, build.plot.rect, build.plot.height, build.plot.door - build.plot.rect.offset)
            # Redefine the plot used by the house, to allow farms to get closer when expanding.
            set_rect_slice(world.plot_map.map, build.plot.rect,  0)
            set_rect_slice(world.plot_map.map, used_ground_rect, 1)

        if not structure:
            continue

        itf.transform.push(Transform(addY(build.plot.rect.begin, build.plot.height)))
        rect = Rect(size=build.plot.rect.size)
        structure.build(itf, rect, world_data)
        itf.transform.pop(Transform(addY(build.plot.rect.begin, build.plot.height)))


def build_walls(itf: Interface, world_data: WorldData, world: World):
    build_wall(itf, world.walls, world_data, world.road_map.map, world)


def build_boats(itf: Interface, world_data: WorldData, world: World):
    for plot in world.water_plots:
        boat = Boat(get_random_wood_type(world_data))

        transform = toHorizontalCenterTransform(plot.rect, Boat.SIZE, plot.height+1)
        itf.transform.push(transform)
        boat.build(itf)
        itf.transform.pop(transform)


def build_statue(itf: Interface, world_data: WorldData, world: World, plot):
    statue = Statue(get_random_wood_type(world_data))

    # Compute the rotation that will turn towards the closest road point
    closest_road_point = world.find_closest_road_point(plot.rect.middle)
    direction = to_basis_vector(closest_road_point - plot.rect.middle)
    # These rotations make assumptions about the orientation of the structures
    if direction.x > 0:
        rotation = 0
    elif direction.y > 0:
        rotation = 1
    elif direction.x < 0:
        rotation = 2
    else:
        rotation = 3
    transform = toRotationCenterTransform(plot.rect, rotation, type(statue).SIZE, plot.height)

    itf.transform.push(transform)
    statue.build(itf)
    itf.transform.pop(transform)


def build_decorative_tree(itf: Interface, world_data: WorldData, world: World, plot):
    tree = Cypres(get_random_wood_type(world_data))

    transform = toFittingRotationCenterTransform(plot.rect, type(tree).SIZE, plot.height)
    itf.transform.push(transform)
    tree.build(itf)
    itf.transform.pop(transform)


def build_extra_buildings(itf: Interface, world_data: WorldData, world: World):
    for plot in world.misc_plots:
        if plot.name == "watchtower":
            build_watchtower(itf, world, plot)

        if plot.name == "statue":
            build_statue(itf, world_data, world, plot)

        if plot.name == "decorative_tree":
            build_decorative_tree(itf, world_data, world, plot)

        if plot.name == "wheat_farm":
            build_agriculture_farm(itf, world_data, world, plot, farm_type="wheat")

        if plot.name == "potato_farm":
            build_agriculture_farm(itf, world_data, world, plot, farm_type="potatoes")

        if plot.name == "beetroot_farm":
            build_agriculture_farm(itf, world_data, world, plot, farm_type="beetroots")

        if plot.name == "vineyard":
            build_vinyard(itf, world_data, plot)

        if plot.name == "animal_farm":
            build_agriculture_farm(itf, world_data, world, plot)

        if plot.name == "fishing_platform":
            build_fishing_platform(itf, world, plot)

        if plot.name == "fountain":
            build_fountain(itf, world, plot)

        if plot.name == "church":
            church = Church()
            church.build(itf, plot, world_data)

        if plot.name == "maze":
            maze = Maze()
            maze.build(itf, plot, world_data)

        if plot.name =="mine_entrance":
            wood_type = random.choice(world_data.wood_types)
            # make sure the plot gets build into the ground instead of on it
            plot.height = plot.height-1
            build_mine_entrance(itf, plot, world, wood_type)

        if plot.name == "city_park":
            build_city_park(itf, world_data, world, plot)

        if plot.name == "city_park2":
            build_city_park(itf, world_data, world, plot)

        if plot.name == "extra_lantern":
            build_extra_lantern(itf, plot)

    build_farm_borders(itf, world_data, world)
