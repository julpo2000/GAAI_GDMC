import random
from glm import ivec3
from agents.building import Building

from mc.block import Block
from mc.geometry import placeList
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY, Area
from mc.worldData import WorldData
from agents.world import World
from prepare_build_area import prepare_build_area
from structures import house
from structures.blacksmith.blacksmith import Blacksmith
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

    itf.transform.pop(transform)


def build_roads(itf: Interface, world_data: WorldData, world: World):
    for road in world.roads:
        locations = road.generate_road_pixel_heights(world_data=world_data)
        placeList(itf, locations, Block(road.block_pallete[(road.id -1) % len(road.block_pallete)]))

        for px in locations:
            area_air = Area(px + ivec3(0, 1, 0), ivec3(1, 60, 1)).inner
            blocks_to_replace = world_data.get_non_air_blocks(area_air)
            placeList(itf, blocks_to_replace, Block("air"))



def build_houses(itf: Interface, worldData: WorldData, world: World):
    # for plot in world.plots:
    #     house.build_in_plot(itf, plot.rect, plot.height, plot.door - plot.rect.offset)

    woodTypes = worldData.trees

    for build in world.buildings:
        structure = None

        wood = random.choice(woodTypes) if woodTypes else ""

        if build.type is Building.Type.Industry:
            structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
        elif build.type is Building.Type.Commerce:
            structure = Marketplace()
        elif build.type is Building.Type.Farm:
            structure = Farm()
        else:
            house.build_in_plot(itf, build.plot.rect, build.plot.height, build.plot.door - build.plot.rect.offset, wood)

        if not structure:
            continue

        itf.transform.push(Transform(addY(build.plot.rect.begin, build.plot.height)))
        rect = Rect(size=build.plot.rect.size)
        structure.build(itf, rect)
        itf.transform.pop(Transform(addY(build.plot.rect.begin, build.plot.height)))




def build_walls(itf: Interface, world_data: WorldData, world: World):
    build_wall(itf, world.walls, world.wall_map.map, world_data, world.road_map.map)
