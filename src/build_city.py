import random
import numpy as np
from glm import ivec2

from mc.block import Block
from mc.geometry import placeArea, placeLine
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, to_basis_vector
from mc.worldData import WorldData

from agents.world import World
from agents.building import Building

from structures import house
from structures.blacksmith.blacksmith import Blacksmith
from structures.boat import Boat
from structures.build_road import build_road_piece, build_bridge
from structures.farm import Farm
from structures.sawmill.sawmill import Sawmill
from structures.marketplace.marketplace import Marketplace
from structures.statue.statue import Statue
from structures.util import get_random_wood_type, toHorizontalCenterTransform, toRotationCenterTransform
from structures.wall import build_wall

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

    print("building decorations..")
    build_decorations(itf, world_data, world)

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
        boat = Boat(get_random_wood_type(world_data))

        transform = toHorizontalCenterTransform(plot.rect, Boat.SIZE, plot.height+1)
        itf.transform.push(transform)
        boat.build(itf)
        itf.transform.pop(transform)


def build_decorations(itf: Interface, world_data: WorldData, world: World):
    road_points_t = np.argwhere(world.road_map.map)

    for plot in world.decoration_plots:
        # Just statues for now
        statue = Statue(get_random_wood_type(world_data))

        # Find the closest road point, according to the L1 distance
        middle = np.array([plot.rect.middle.x, plot.rect.middle.y])
        closest_road_point = road_points_t[np.argmin(np.sum(np.abs(road_points_t - middle), axis=1))]

        # placeLine(
        #     itf,
        #     addY(ivec2(middle[0], middle[1]), plot.height+1),
        #     addY(ivec2(closest_road_point[0], closest_road_point[1]), plot.height+1),
        #     Block("red_concrete")
        # )

        # Compute the rotation that will turn towards the closest road point
        direction = closest_road_point - middle
        direction = to_basis_vector(ivec2(direction[0], direction[1]))
        # These rotations make assumptions about the orientation of statues
        if   direction.x > 0: rotation = 0
        elif direction.y > 0: rotation = 1
        elif direction.x < 0: rotation = 2
        else                : rotation = 3

        transform = toRotationCenterTransform(plot.rect, rotation, Statue.SIZE, plot.height)
        itf.transform.push(transform)
        statue.build(itf)
        itf.transform.pop(transform)
