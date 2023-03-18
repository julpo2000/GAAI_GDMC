#!/usr/bin/env python3
import os
import random
from glm import ivec2, ivec3
from agents.plot import Plot, Road
from agents.world import World
from gdpc.block import Block
from gdpc.geometry import placeLine
from gdpc.editor import Editor
from gdpc.vector_tools import SOUTH, EAST, UP, Box, Rect, addY
from gdpc.transform import Transform
from mc.legacy_functions import line_to_voxels
from mc.worldData import WorldData
from structures import house
from structures.boat import Boat
from structures.large_boat.large_boat import LargeBoat
from structures.markethouse.markethouse import MarketHouse
from structures.church import Church
from structures.farms.vinyard import build_vinyard
from structures.furniture.bed import Bed
from structures.furniture.clock import Clock
from structures.furniture.interior import Interior
from structures.furniture.kitchen import Kitchen
from structures.furniture.metal_workshop import MetalWorkshop
from structures.furniture.piano import Piano
from structures.furniture.random_generators import random_wood_type
from structures.furniture.shelf import Shelf
from structures.furniture.table import Table
from structures.furniture.workbench import Workbench
from structures.marketplace.marketplace import Marketplace
from structures.maze import Maze
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw
from structures.sawmill.sawmill import Sawmill
from structures.statue.statue import Statue
from structures.statue.statue_objects import HandheldLantern, Hoe, Shield, StoneTorch, Sword, WarBanner
from structures.trees.cypres import Cypres
from util.range import Range
from structures.balloon import build_balloon
script_dir = os.path.dirname(os.path.realpath(__file__))
from timeit import default_timer as timer



def main():
    build_rect = Editor().getBuildArea().toRect()
    world_data = WorldData(build_rect.eroded(1), debug_plot=False)
    world_data.wood_types.append("spruce")
    world = World(build_rect=build_rect, world_data=world_data)
    print(f"Build area: {build_rect}")
    editor = Editor()
    floorY = 4 # For superflat
    editor.transform.push(Transform(addY(build_rect.begin, floorY)))
    world_data.wood_types = ["oak", "birch", "spruce", "acacia", "dark_oak", "jungle"]
    test_markethouse(editor, world, world_data)
    
                
    editor.flushBuffer()

def test_marketplace(editor, world_data):
    struct = Marketplace()
    struct.build(editor, Rect(size=ivec2(20,20)), world_data)

def test_house(editor, world):
    house.build_in_plot(editor, world, Plot(Rect(ivec2(0,0),ivec2(27,27)), ivec2(12,0), 0, 0, ivec2(), ""))

def test_interior(editor):
    area = Box(size=ivec3(7,10,7))
    struct = Interior(area, "spruce")
    struct.build(editor, area)

def test_maze(world_data, editor, world):
    struct = Maze()
    struct.build(editor, world_data, world, Plot(Rect(ivec2(0,0),ivec2(27,27)), ivec2(), 0, 0, ivec2(), ""))

def test_church(world_data, editor):
    struct = Church()
    struct.build(editor, Plot(Rect(ivec2(0,0),ivec2(40,40)), ivec2(), 0, 0, ivec2(), ""), world_data)

def test_vinyard(world_data, editor):
    editor.transform.push(Transform(addY(world_data.build_rect.begin, 0)))
    build_vinyard(editor, world_data, Plot(Rect(ivec2(1,1),ivec2(36,24)), ivec2(), 0, 0, ivec2(), ""))

def test_markethouse(editor, world, world_data):
    house = MarketHouse(world)
    x = 22 # random.randint(21,30)
    y = 22 # random.randint(21,30)
    size = ivec2(x,y)
    rect = Rect(size=size)
    world.roads.append(Road(0, 1))
    start = timer()
    for i in range(5):
        print(i)
        house.build(editor, world_data, Plot(rect, ivec2(), 0, 0, ivec2(), ""))
        editor.transform.push(Transform(EAST * 22))
    end = timer()
    print(end - start, " seconds")


def test_tree(editor):
    test_struct(editor, [Cypres(random_wood_type()) for i in range(10)])


def test_boat(editor):
    test_struct(editor, Boat(random_wood_type()))


def test_statue(editor):
    test_struct(editor, Statue(random_wood_type()), spacing=7)


def test_statue_objects(editor):
    structs = [
        Shield("spruce"),
        HandheldLantern(),
        Sword("granite"),
        Hoe("polished_blackstone"),
        StoneTorch("diorite"),
        WarBanner("birch"),
    ]
    test_struct(editor, structs)


def test_furniture(editor):
    structs = [
        Piano("spruce"),
        Shelf("oak"),
        Table("birch"),
        Workbench("dark_oak"),
        Clock("acacia"),
        Bed(),
        MetalWorkshop(),
        Kitchen(),
    ]
    test_struct(editor, structs)


def test_struct(editor, struct, spacing=5, n=10):
    if type(struct) is list:
            n = len(struct)

    for i in range(n):
        if type(struct) is list:
            struct[i].build(editor)
        else:
            struct.build(editor)
        editor.transform.push(Transform(EAST * spacing))


if __name__ == '__main__':
    main()
