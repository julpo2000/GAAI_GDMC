import random
from glm import ivec2, ivec3
import numpy as np
from gdpc.vector_tools import NORTH, DOWN, SOUTH, EAST, WEST, UP, XYZ, XZ, Box, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine
from structures.blacksmith.furnace import Furnace
from gdpc.lookup import DYE_COLORS

class Shield:
    def __init__(self, wood: str):
        self.wood = wood
    
    def build(self, editor: Editor):
        editor.transform.push(Transform(EAST*2+NORTH))
        area = Box(size=ivec3(1,3,3))
        placeBox(editor, area, Block(f"{self.wood}_planks"))
        editor.placeBlock(ivec3(), Block(f"{self.wood}_slab", states={"type": "top"}))
        editor.placeBlock(ivec3(0,0,2), Block(f"{self.wood}_slab", states={"type": "top"}))
        editor.placeBlock(ivec3(0,3,0), Block(f"{self.wood}_slab"))
        editor.placeBlock(ivec3(0,3,2), Block(f"{self.wood}_slab"))
        editor.transform.pop(Transform(EAST*2+NORTH))


class HandheldLantern:
    def build(self, editor: Editor):
        editor.placeBlock(ivec3(), Block(f"chain"))
        if bool(random.getrandbits(1)):
            editor.placeBlock(DOWN, Block(f"chain"))
            editor.placeBlock(DOWN * 2, Block(f"sea_lantern"))
        else:
            editor.placeBlock(DOWN, Block(f"sea_lantern"))

class Sword:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, editor: Editor):
        for i in range(2):
            area = Box(offset=UP, size=ivec3(5,1,1))
            placeBox(editor, area, Block(self.stone_wall))
            area = Box(offset=2*EAST, size=XYZ + UP*2)
            placeBox(editor, area, Block(self.stone_wall))

class Hoe:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, editor: Editor):
        for i in range(2):
            area = Box(offset=UP, size=ivec3(5,1,1))
            placeBox(editor, area, Block(self.stone_wall))
            area = Box(offset=4*EAST, size=XYZ + UP)
            placeBox(editor, area, Block(self.stone_wall))

class StoneTorch:
    def __init__(self, stone: str):
        self.stone = stone
        self.stone_wall = convert_stone_to_other(stone, "wall")
    
    def build(self, editor: Editor):
        area = Box(size=XYZ + UP*3)
        placeBox(editor, area, Block(self.stone_wall))
        editor.placeBlock(UP*4, Block(self.stone))
        editor.placeBlock(UP*5, Block("campfire"))

class WarBanner:
    def __init__(self, wood):
        self.wood = wood
        self.color = random.choice(list(DYE_COLORS))
    
    def build(self, editor: Editor):
        for i in range(2):
            area = Box(size=XYZ + UP*4)
            placeBox(editor, area, Block(f"{self.wood}_fence"))
            area = Box(offset=UP*4+NORTH,size=XYZ + 2 * SOUTH)
            placeBox(editor, area, Block(f"{self.wood}_fence"))
        editor.placeBlock(UP*4, Block(f"{self.color}_wool"))
        editor.placeBlock(UP*4 + EAST, Block(f"{self.color}_wall_banner", states={"facing": "east"}))

def convert_stone_to_other(stone, other):
    if stone[-6:] == "bricks":
        stone = stone[:-1]

    return f"{stone}_{other}"