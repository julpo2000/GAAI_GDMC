import random
from glm import ivec3
from agents.building import Building

from mc.block import Block
from mc.geometry import placeList, placeArea
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, Area, rotatedAreaTransform
from mc.worldData import WorldData
from agents.world import World
from prepare_build_area import prepare_build_area
from structures import house
from structures.blacksmith.blacksmith import Blacksmith
from structures.boat import Boat
from structures.build_road import build_road_piece, build_bridge
from structures.farm import Farm
from structures.sawmill.sawmill import Sawmill
from structures.marketplace.marketplace import Marketplace
from structures.wall import build_wall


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
    build_decorations(itf, world)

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
            structure = Marketplace()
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
        wood_type = "oak" if world_data.wood_types is None else random.choice(world_data.wood_types)
        boat = Boat(wood_type)

        if plot.rect.size.x > plot.rect.size.y:
            rotation_candidates = [0,2]
        elif plot.rect.size.x < plot.rect.size.y:
            rotation_candidates = [1,3]
        else:
            rotation_candidates = [0,1,2,3]
        rotation = random.choice(rotation_candidates)

        transform = rotatedAreaTransform(plot.rect.toArea(plot.height+1), rotation)
        itf.transform.push(transform)
        boat.build(itf)
        itf.transform.pop(transform)


def build_decorations(itf: Interface, world: World):
    for plot in world.decoration_plots:
        height = plot.height

        area = Rect(plot.rect.offset, plot.rect.size).toArea(offsetY=height, sizeY=1)
        placeArea(itf, area,  Block("purple_wool"))
