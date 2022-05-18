from glm import ivec3

from mc.block import Block
from mc.geometry import placeList
from mc.interface import Interface
from mc.vectorUtil import Transform, addY, Area
from mc.worldData import WorldData
from agents.world import World
from prepare_build_area import prepare_build_area
from structures import house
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



def build_houses(itf: Interface, _: WorldData, world: World):
    for plot in world.plots:
        house.build_in_plot(itf, plot.rect, plot.height, plot.door - plot.rect.offset)


def build_walls(itf: Interface, world_data: WorldData, world: World):
    build_wall(itf, world.walls, world.wall_map.map, world_data, world.road_map.map)
