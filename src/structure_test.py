#!/usr/bin/env python3
import os
from glm import ivec2, ivec3
from mc.interface import Interface, getBuildArea
from mc.vectorUtil import UP, Rect, Transform, addY
from structures.boat import Boat
from structures.furniture.bed import Bed
from structures.furniture.clock import Clock
from structures.furniture.kitchen import Kitchen
from structures.furniture.metal_workshop import MetalWorkshop
from structures.furniture.piano import Piano
from structures.furniture.random_generators import random_wood_type
from structures.furniture.shelf import Shelf
from structures.furniture.table import Table
from structures.furniture.workbench import Workbench
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw
from structures.sawmill.sawmill import Sawmill
from structures.statue.statue import Statue
from structures.statue.statue_objects import HandheldLantern, Hoe, Shield, StoneTorch, Sword, WarBanner
script_dir = os.path.dirname(os.path.realpath(__file__))

def main():
    # get build area and start build interface
    build_rect = getBuildArea().toRect()
    print(f"Build area: {build_rect}")
    itf = Interface(buffering=True)
    area_start = addY(build_rect.begin, 0)
    itf.transform.push(Transform(area_start))
    # test_furniture(itf)
    # test_statue_objects(itf)
    # test_statues(itf)
    test_boats(itf)

def test_boats(itf):
    floorY = 4
    itf.transform.push(Transform(UP * floorY))

    for i in range(15):
        structure = Boat(random_wood_type())
        structure.build(itf)
        itf.transform.push(Transform(ivec3(0,0,4)))

def test_statues(itf):
    floorY = 4
    itf.transform.push(Transform(UP * floorY))

    for i in range(20):
        structure = Statue("spruce")
        structure.build(itf)
        itf.transform.push(Transform(ivec3(0,0,7)))

    
def test_statue_objects(itf):
    floorY = 4
    itf.transform.push(Transform(UP * floorY))

    structure = Shield("spruce")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = HandheldLantern()
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Sword("granite")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Hoe("polished_blackstone")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = StoneTorch("diorite")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = WarBanner("birch")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

def test_furniture(itf):
    floorY = 4
    itf.transform.push(Transform(UP * floorY))

    structure = Piano("spruce")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Shelf("oak")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Table("birch")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Workbench("dark_oak")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Clock("acacia")
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Bed()
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))
    
    structure = MetalWorkshop()
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))

    structure = Kitchen()
    structure.build(itf)
    itf.transform.push(Transform(ivec3(0,0,4)))


if __name__ == '__main__':
    main()