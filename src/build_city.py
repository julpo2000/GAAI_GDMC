import random

import numpy as np

from mc.block import Block
from mc.geometry import placeArea
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, centeredSubRectOffset
from mc.worldData import WorldData

from agents.world import World
from agents.building import Building

from structures import house
from structures.blacksmith.blacksmith import Blacksmith
from structures.boat import Boat
from structures.build_road import build_road_piece, build_bridge
from structures.cell_house.cell_house import CellHouse
from structures.farm import Farm
from structures.sawmill.sawmill import Sawmill
from structures.marketplace.marketplace import Marketplace
from structures.statue.statue import Statue
from structures.trees.cypres import Cypres
from structures.util import get_random_wood_type, toFittingRotationCenterTransform, toHorizontalCenterTransform, toHorizontalTransform
from structures.wall import build_wall

from prepare_build_area import prepare_build_area
from structures.watchtower import build_watchtower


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

    print("building decorations..")
    build_decorations(itf, world_data, world)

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

    wood_types = world_data.wood_types

    for build in world.buildings:
        structure = None

        wood_type = random.choice(wood_types) if wood_types else ""

        if build.type is Building.Type.Industry:
            structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
        elif build.type is Building.Type.Commerce:
            structure = Marketplace() if bool(random.getrandbits(1)) else CellHouse()
        elif build.type is Building.Type.Farm:
            structure = Farm()
        else:
            house.build_in_plot(itf, world_data, build.plot.rect, build.plot.height, build.plot.door - build.plot.rect.offset, wood_type)

        if not structure:
            continue

        itf.transform.push(Transform(addY(build.plot.rect.begin, build.plot.height)))
        rect = Rect(size=build.plot.rect.size)
        structure.build(itf, rect, world_data)
        itf.transform.pop(Transform(addY(build.plot.rect.begin, build.plot.height)))


def build_walls(itf: Interface, world_data: WorldData, world: World):
    build_wall(itf, world.walls, world_data, world.road_map.map)


def build_boats(itf: Interface, world_data: WorldData, world: World):
    for plot in world.water_plots:
        boat = Boat(get_random_wood_type(world_data))

        transform = toHorizontalCenterTransform(plot.rect, Boat.SIZE, plot.height+1)
        itf.transform.push(transform)
        boat.build(itf)
        itf.transform.pop(transform)


def build_decorations(itf: Interface, world_data: WorldData, world: World):
    for plot in world.decoration_plots:
        if np.random.uniform() < 0.3:
            deco = Statue(get_random_wood_type(world_data))
        else:
            deco = Cypres(get_random_wood_type(world_data))

        # TODO: maybe rotate them towards the center of the city instead?
        transform = toFittingRotationCenterTransform(plot.rect, type(deco).SIZE, plot.height)
        itf.transform.push(transform)
        deco.build(itf)
        itf.transform.pop(transform)


def build_extra_buildings(itf: Interface, world_data: WorldData, world: World):
    for plot in world.extra_plots:
        build_watchtower(itf, plot)


