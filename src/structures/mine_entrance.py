import random
import numpy as np
from glm import ivec2, ivec3

from gdpc.block import Block
from gdpc.vector_tools import Rect
from gdpc.transform import Transform
from gdpc.editor import Editor
from gdpc.geometry import placeLine, placeRect
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import bottomToRoadCenterTransform, get_random_wood_type


MINE_SIZE = ivec2(7,7)


def build_mine_entrance(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    wood_type = get_random_wood_type(world_data)
    stone_blocks = ["cobblestone", "stone", "andesite", "cobblestone", "stone", "andesite", "coal_ore", "iron_ore"]

    transform = bottomToRoadCenterTransform(plot.rect, world, MINE_SIZE, plot.height-1)
    editor.transform.push(transform)

    # calculate height and depth based on plot_height
    height = 3
    depth = plot.rect.size.x - 2
    depth = depth if plot.height - depth > 0 else plot.height-1
    # place stone at ground level
    for x in range(plot.rect.size.x):
        for z in range(plot.rect.size.y):
            editor.placeBlock(Transform(ivec3(x,0,z)), Block(stone_blocks))

    # clear area above the stone
    for y in range(1, height):
        placeRect(editor, Rect(size=ivec2(plot.rect.size.x, plot.rect.size.y)), y, Block("air"))

    # place wood pillars at 4 corners
    placeLine(editor, first=ivec3(plot.rect.size.x-2, 0, plot.rect.size.y-2), last=ivec3(plot.rect.size.x-2, height, plot.rect.size.y-2),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(1, 0, plot.rect.size.y-2), last=ivec3(1, height, plot.rect.size.y-2),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(plot.rect.size.x-2, 0, 1), last=ivec3(plot.rect.size.x-2, height, 1),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(1, 0, 1), last=ivec3(1, height, 1),block=Block(wood_type+"_wood"))

    # place fences in between wood pillars
    for y in range(1, height+1):
        # first fill in all fence spots with dirt.
        # This makes sure that the fence detects a block next to it upon placement. Otherwise the connections between fences don't work correctly
        placeLine(editor, first=ivec3(plot.rect.size.x-3, y, plot.rect.size.y-2), last=ivec3(2, y, plot.rect.size.y-2),block=Block("dirt"))
        placeLine(editor, first=ivec3(plot.rect.size.x-2, y, plot.rect.size.y-3), last=ivec3(plot.rect.size.x-2, y, 2),block=Block("dirt"))
        placeLine(editor, first=ivec3(1, y, plot.rect.size.y-3), last=ivec3(1, y, 2),block=Block("dirt"))

        # Place the fences
        placeLine(editor, first=ivec3(plot.rect.size.x-3, y, plot.rect.size.y-2), last=ivec3(2, y, plot.rect.size.y-2),block=Block(wood_type+"_fence"))
        placeLine(editor, first=ivec3(plot.rect.size.x-2, y, plot.rect.size.y-3), last=ivec3(plot.rect.size.x-2, y, 2),block=Block(wood_type+"_fence"))
        placeLine(editor, first=ivec3(1, y, plot.rect.size.y-3), last=ivec3(1, y, 2),block=Block(wood_type+"_fence"))

    # randomly chose which function is used to build the remaining part
    func = random.choice([entrance_rails, entrance_ladder])
    func(editor, plot, height, depth, stone_blocks, wood_type)

    editor.transform.pop(transform)

def entrance_ladder(editor: Editor, plot: Plot, height, depth, stone_blocks, wood_type):
    # create hole
    for i in range(depth):
        # place blocks surounding the hole so you only see stone
        placeRect(editor, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y-2), offset=ivec2(1, 1)), -i, Block(stone_blocks))
        # clear hole
        placeRect(editor, Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-4), offset=ivec2(2,2)), -i, Block("air"))

    # place black concrete at the bottom
    placeRect(editor, Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-4), offset=ivec2(2,2)), -depth, Block("black_concrete"))

    # place wood pillar in the middle with a ladder on it
    middle = ivec2(np.floor(plot.rect.size.x/2), np.floor(plot.rect.size.y/2))
    placeLine(editor, first=ivec3(middle.x, height, middle.y), last=ivec3(middle.x, -depth+1, middle.y), block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(middle.x, height, middle.y-1), last=ivec3(middle.x, -depth+1, middle.y-1), block=Block("ladder", states={"facing": "north"}))

def entrance_rails(editor: Editor, plot: Plot, height, depth, stone_blocks, wood_type):
    # build staircase down
    for i in range(depth):
        # place blocks surounding the staircase so you only see stone
        placeRect(editor, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y-i), offset=ivec2(1, i)), -i, Block(stone_blocks))
        # place the staircase
        stair_rect = Rect(size=ivec2(plot.rect.size.x-4, plot.rect.size.y-2-i), offset=ivec2(2, 1+i))
        placeRect(editor, stair_rect, -i, Block("air"))
        # place the rails
        editor.placeBlock(Transform(ivec3(np.floor(plot.rect.size.x/2),-i,1+i)) , Block("rail"))

    # place the rails on the top level
    editor.placeBlock(Transform(ivec3(np.floor(plot.rect.size.x/2),1,0)) , Block("rail"))

    # place blocks that have been removed back beneath the fences
    placeLine(editor, first=ivec3(plot.rect.size.x-3, 0, plot.rect.size.y-2), last=ivec3(2, 0, plot.rect.size.y-2),block=Block(stone_blocks))

    # place lowest level of stone
    placeRect(editor, Rect(size=ivec2(plot.rect.size.x-2, plot.rect.size.y-depth), offset=ivec2(1, depth)), -depth, Block(stone_blocks))

    # place black concrete at the end to make it look deeper
    for y in range(1, depth):
        placeLine(editor, first=ivec3(plot.rect.size.x-3, -y, plot.rect.size.y-1), last=ivec3(2, -y, plot.rect.size.y-1),block=Block("black_concrete"))

    # place wood pillars at 4 corners
    placeLine(editor, first=ivec3(plot.rect.size.x-2, -depth, plot.rect.size.y-2), last=ivec3(plot.rect.size.x-2, 0, plot.rect.size.y-2),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(1, -depth, plot.rect.size.y-2), last=ivec3(1, 0, plot.rect.size.y-2),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(plot.rect.size.x-2, -depth, 1), last=ivec3(plot.rect.size.x-2, 0, 1),block=Block(wood_type+"_wood"))
    placeLine(editor, first=ivec3(1, -depth, 1), last=ivec3(1, 0, 1),block=Block(wood_type+"_wood"))
