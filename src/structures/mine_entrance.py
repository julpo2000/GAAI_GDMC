from dataclasses import replace
from os import name
import random
import numpy as np

from glm import ivec2, ivec3
from agents.plot import Plot
from agents.world import World
from mc.block import Block
from mc.vectorUtil import Transform, addY, UP, Rect, Area
from mc.interface import Interface
from structures.util import get_random_wood_type
from mc.geometry import placeArea, placeLine, placeRect

def build_mine_entrance(itf: Interface, plot: Plot):
    # todo clear area
    # make sure the plot gets build into the ground instead of on it
    plot.height = plot.height-1

    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    itf.transform.push(rect_translation)
    stone_blocks = ["cobblestone", "stone", "andesite", "cobblestone", "stone", "andesite", "coal_ore", "iron_ore"]
    # place stone at ground level
    for x in range(plot.rect.size.x):
        for z in range(plot.rect.size.y):
            itf.placeBlock(Transform(ivec3(x,0,z)), Block(stone_blocks))

    # calculate 
    height = 3
    depth = plot.rect.size.x - 2
    depth = depth if plot.height - depth > 0 else plot.height
    # place wood pillars at 4 corners
    placeLine(itf, first=ivec3(plot.rect.size.x-2, 0, plot.rect.size.y-2), last=ivec3(plot.rect.size.x-2, height, plot.rect.size.y-2),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(1, 0, plot.rect.size.y-2), last=ivec3(1, height, plot.rect.size.y-2),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(plot.rect.size.x-2, 0, 1), last=ivec3(plot.rect.size.x-2, height, 1),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(1, 0, 1), last=ivec3(1, height, 1),block=Block("oak_wood"))
    
    # place fences in between wood pillars 
    for y in range(1, height+1):
        # first fill in all fence spots with dirt. 
        # This makes sure that the fence detects a block next to it upon placement. Otherwise the connections between fences don't work correctly
        placeLine(itf, first=ivec3(plot.rect.size.x-3, 0+y, plot.rect.size.y-2), last=ivec3(2, 0+y, plot.rect.size.y-2),block=Block("dirt"))
        placeLine(itf, first=ivec3(plot.rect.size.x-2, 0+y, plot.rect.size.y-3), last=ivec3(plot.rect.size.x-2, 0+y, 2),block=Block("dirt"))
        placeLine(itf, first=ivec3(1, 0+y, plot.rect.size.y-3), last=ivec3(1, 0+y, 2),block=Block("dirt"))

        # Place the fences
        placeLine(itf, first=ivec3(plot.rect.size.x-3, 0+y, plot.rect.size.y-2), last=ivec3(2, 0+y, plot.rect.size.y-2),block=Block("oak_fence"))
        placeLine(itf, first=ivec3(plot.rect.size.x-2, 0+y, plot.rect.size.y-3), last=ivec3(plot.rect.size.x-2, 0+y, 2),block=Block("oak_fence"))
        placeLine(itf, first=ivec3(1, 0+y, plot.rect.size.y-3), last=ivec3(1, 0+y, 2),block=Block("oak_fence"))

    func = random.choice([entrance_rails, entrance_ladder])
    func(itf, plot, height, depth, stone_blocks)

    itf.transform.pop(rect_translation)

def entrance_ladder(itf: Interface, plot: Plot, height, depth, stone_blocks):
    # create hole
    for i in range(depth):
        # place blocks surounding the hole so you only see stone
        placeRect(itf, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y-2), offset=ivec2(1, 1)), 0-i, Block(stone_blocks))  
        # clear hole
        placeRect(itf, Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-4), offset=ivec2(2,2)), 0-i, Block("air"))
    
    # place black concrete at the bottom
    placeRect(itf, Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-4), offset=ivec2(2,2)), -depth, Block("black_concrete"))

    # place wood pillar in the middle with a ladder on it
    middle = ivec2(np.floor(plot.rect.size.x/2), np.floor(plot.rect.size.y/2))
    placeLine(itf, first=ivec3(middle.x, 0+height, middle.y), last=ivec3(middle.x, -depth+1, middle.y), block=Block("oak_wood"))
    placeLine(itf, first=ivec3(middle.x, 0+height, middle.y-1), last=ivec3(middle.x, -depth+1, middle.y-1), block=Block("ladder")) 

def entrance_rails(itf: Interface, plot: Plot, height, depth, stone_blocks):
    # build staircase down
    for i in range(depth):
        # place blocks surounding the staircase so you only see stone
        placeRect(itf, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y-i), offset=ivec2(1, i)), -i, Block(stone_blocks))
        # place the staircase
        stair_rect = Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-2-i), offset=ivec2(2, 1+i))
        placeRect(itf, stair_rect, -i, Block("air"))
        # place the rails
        itf.placeBlock(Transform(ivec3(np.floor(plot.rect.size.x/2),-i,1+i)) , Block("rail"))
    
    # place the rails on the top level
    itf.placeBlock(Transform(ivec3(np.floor(plot.rect.size.x/2),0+1,0)) , Block("rail"))

    # place blocks that have been removed back beneath the fences
    placeLine(itf, first=ivec3(plot.rect.size.x-3, 0, plot.rect.size.y-2), last=ivec3(2, 0, plot.rect.size.y-2),block=Block(stone_blocks))

    # place lowest level of stone
    placeRect(itf, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y+depth), offset=ivec2(1, depth)), -depth, Block(stone_blocks))

    # place black concrete at the end to make it look deeper
    for y in range(1, depth):
        placeLine(itf, first=ivec3(plot.rect.size.x-3, -y, plot.rect.size.y-1), last=ivec3(2, -y, plot.rect.size.y-1),block=Block("black_concrete"))

    # place wood pillars at 4 corners
    placeLine(itf, first=ivec3(plot.rect.size.x-2, -depth, plot.rect.size.y-2), last=ivec3(plot.rect.size.x-2, 0, plot.rect.size.y-2),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(1, -depth, plot.rect.size.y-2), last=ivec3(1, 0, plot.rect.size.y-2),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(plot.rect.size.x-2, -depth, 1), last=ivec3(plot.rect.size.x-2, 0, 1),block=Block("oak_wood"))
    placeLine(itf, first=ivec3(1, -depth, 1), last=ivec3(1, 0, 1),block=Block("oak_wood"))

