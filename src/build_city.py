import random
from glm import ivec2, ivec3
import interface
from numpy import place
from agents import world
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
from structures.build_road import build_road_piece, build_bridge
from structures.farm import Farm
from structures.sawmill.sawmill import Sawmill
from structures.marketplace.marketplace import Marketplace
from structures.wall import build_wall

import concurrent.futures # asynchronous for buildHouse
import copy
import time
from util.util import stdoutToStderr
with stdoutToStderr(): # GDPC outputting to stdout on import messes with some scripts
    from gdpc import interface as interface_gdpc# Import interface for runCommand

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
    #build_houses_speedtest(itf, world_data, world)
    build_houses_asynchronous(itf, world_data, world)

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

    wood_types = world_data.trees

    for build in world.buildings:
        structure = None

        wood = random.choice(wood_types) if wood_types else ""

        if build.type is Building.Type.Industry:
            structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
        elif build.type is Building.Type.Commerce:
            structure = Marketplace()
        elif build.type is Building.Type.Farm:
            structure = Farm()
        else:
            house.build_in_plot(itf, world_data, build.plot.rect, build.plot.height, build.plot.door - build.plot.rect.offset, wood)

        if not structure:
            continue

        itf.transform.push(Transform(addY(build.plot.rect.begin, build.plot.height)))
        rect = Rect(size=build.plot.rect.size)
        structure.build(itf, rect, world_data)
        itf.transform.pop(Transform(addY(build.plot.rect.begin, build.plot.height)))

def build_houses_asynchronous(itf: Interface, world_data: WorldData, world: World):
    with concurrent.futures.ThreadPoolExecutor() as executor:
        for build in world.buildings:
            itf.sendBufferedBlocks()
            new_itf = Interface(copy.deepcopy(itf.transform), buffering=True)
            input = [new_itf, world_data, world, build]
            new_itf.sendBufferedBlocks()
            executor.submit(build_single_house, input)    

def build_single_house(input):
    itf = input[0]
    world_data = input[1]
    world = input[2]
    build = input[3]
    wood_types = world_data.trees

    structure = None

    wood = random.choice(wood_types) if wood_types else ""
    if build.type is Building.Type.Industry:
        structure = Sawmill() if bool(random.getrandbits(1)) else Blacksmith()
    elif build.type is Building.Type.Commerce:
        structure = Marketplace()
    elif build.type is Building.Type.Farm:
        structure = Farm()
    else:
        house.build_in_plot(itf, world_data, build.plot.rect, build.plot.height, build.plot.door - build.plot.rect.offset, wood)
    if not structure:
        return
    itf.transform.push(Transform(addY(build.plot.rect.begin, build.plot.height)))
    rect = Rect(size=build.plot.rect.size)
    structure.build(itf, rect, world_data)
    itf.transform.pop(Transform(addY(build.plot.rect.begin, build.plot.height)))
    itf.sendBufferedBlocks()

def build_houses_speedtest(itf: Interface, world_data: WorldData, world: World):
    # clear_build_area_superflat(itf, world_data, world)
    # itf.sendBufferedBlocks()
     
    # original test
    new_itf = Interface(copy.deepcopy(itf.transform), buffering=True)

    start_time = time.time()

    build_houses(new_itf, world_data, world)
    new_itf.sendBufferedBlocks()
    
    stop_time = time.time()
    print("Total time for original: ", stop_time-start_time)
    
    # clear_build_area_superflat(new_itf, world_data, world) # reset area
    # new_itf.sendBufferedBlocks()

    # time.sleep(10)
    x1, _, z1, x2, _, z2 = build_area = interface_gdpc.requestBuildArea()
    interface_gdpc.setBuildArea(x1=x1+350, z1=z1, x2=x2+350, y1=0, y2=256, z2=z2)

    # asynchronous test
    newer_itf = Interface(copy.deepcopy(itf.transform) @ Transform(translation=ivec3(350, 0, 0)), buffering=True)

    start_time = time.time()

    build_houses_asynchronous(newer_itf, world_data, world)
    newer_itf.sendBufferedBlocks()
    
    stop_time = time.time()
    print("Total time for asynchronous: ", stop_time-start_time)


def clear_build_area_superflat(itf: Interface, world_data: WorldData, world: World):
    # replace build blocks so we can build the exact city again
    # only works for superflat
    blocks_to_check = []
    blocks_to_replace = []
    # clear area
    for y in range(4, 30):
        for x in range(world_data.build_rect.size.x):
            for z in range(world_data.build_rect.size.y):
                blocks_to_check.append(ivec3(x,y,z))
    
    blocks_to_replace = world_data.get_non_air_blocks(blocks_to_check = blocks_to_check)
    placeList(itf, blocks_to_replace, Block("air"))
    blocks_to_replace.clear()

    itf.sendBufferedBlocks()
    
    # # replace path with grass
    blocks_to_replace.clear()
    y = 3
    for x in range(world_data.build_rect.size.x):
        for z in range(world_data.build_rect.size.y):
            blocks_to_replace.append(ivec3(x,y,z))
    placeList(itf, blocks_to_replace, Block("grass_block"))
    


def build_walls(itf: Interface, world_data: WorldData, world: World):
    build_wall(itf, world.walls, world_data, world.road_map.map)
