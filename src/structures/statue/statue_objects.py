import random
from glm import ivec2, ivec3
import numpy as np
from mc.vectorUtil import BACK, DOWN, FORWARD, LEFT, RIGHT, UP, XYZ, XZ, Area, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine
from structures.blacksmith.furnace import Furnace
from gdpc.lookup import COLORS

class Shield:
    def __init__(self, wood: str):
        self.wood = wood
    
    def build(self, itf: Interface):
        itf.transform.push(Transform(LEFT*2+BACK))
        area = Area(size=ivec3(1,3,3))
        placeArea(itf, area, Block(f"{self.wood}_planks"))
        itf.placeBlock(ivec3(), Block(f"{self.wood}_slab", otherData="type=top"))
        itf.placeBlock(ivec3(0,0,2), Block(f"{self.wood}_slab", otherData="type=top"))
        itf.placeBlock(ivec3(0,3,0), Block(f"{self.wood}_slab"))
        itf.placeBlock(ivec3(0,3,2), Block(f"{self.wood}_slab"))
        itf.transform.pop(Transform(LEFT*2+BACK))


class HandheldLantern:
    def build(self, itf: Interface):
        itf.placeBlock(ivec3(), Block(f"chain"))
        if bool(random.getrandbits(1)):
            itf.placeBlock(DOWN, Block(f"chain"))
            itf.placeBlock(DOWN * 2, Block(f"sea_lantern"))
        else:
            itf.placeBlock(DOWN, Block(f"sea_lantern"))

class Sword:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, itf: Interface):
        for i in range(2):
            area = Area(offset=UP, size=ivec3(5,1,1))
            placeArea(itf, area, Block(self.stone_wall))
            area = Area(offset=2*LEFT, size=XYZ + UP*2)
            placeArea(itf, area, Block(self.stone_wall))

class Hoe:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, itf: Interface):
        for i in range(2):
            area = Area(offset=UP, size=ivec3(5,1,1))
            placeArea(itf, area, Block(self.stone_wall))
            area = Area(offset=4*LEFT, size=XYZ + UP)
            placeArea(itf, area, Block(self.stone_wall))

class StoneTorch:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, itf: Interface):
        area = Area(size=XYZ + UP*3)
        placeArea(itf, area, Block(self.stone_wall))
        itf.placeBlock(UP*4, Block(self.stone))
        itf.placeBlock(UP*5, Block("campfire"))

class WarBanner:
    def __init__(self, wood):
        self.wood = wood
        self.color = random.choice(COLORS)
    
    def build(self, itf: Interface):
        for i in range(2):
            area = Area(size=XYZ + UP*4)
            placeArea(itf, area, Block(f"{self.wood}_fence"))
            area = Area(offset=UP*4+BACK,size=XYZ + 2 * FORWARD)
            placeArea(itf, area, Block(f"{self.wood}_fence"))
        itf.placeBlock(UP*4, Block(f"{self.color}_wool"))
        itf.placeBlock(UP*4 + LEFT, Block(f"{self.color}_wall_banner", facing="east"))

def convert_stone_to_other(stone, other):
    if stone[-6:] == "bricks":
        stone = stone[:-1]

    return f"{stone}_{other}"