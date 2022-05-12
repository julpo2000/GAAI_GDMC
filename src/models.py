# This file contains models created using pullModel.py. It's not intended to be readable.
# Code folding is recommended.

from glm import ivec3

from mc.model import Model
from mc.block import Block


testShape=Model(
    size=ivec3( 4, 3, 4 ), blocks=[[[Block("minecraft:yellow_concrete"), Block("minecraft:blue_concrete"), Block("minecraft:blue_concrete"), Block("minecraft:blue_concrete")], [Block("minecraft:lime_concrete"), None, None, None], [Block("minecraft:lime_concrete"), None, None, None]], [[Block("minecraft:red_concrete"), Block("minecraft:purpur_stairs",facing="north",otherData="half=bottom,waterlogged=false,shape=inner_left"), Block("minecraft:purpur_stairs",facing="west",otherData="half=bottom,waterlogged=false,shape=straight"), Block("minecraft:purpur_stairs",facing="south",otherData="half=bottom,waterlogged=false,shape=inner_right")], [None, None, None, None], [None, None, None, None]], [[Block("minecraft:red_concrete"), Block("minecraft:purpur_stairs",facing="north",otherData="half=bottom,waterlogged=false,shape=straight"), None, None], [None, None, None, None], [None, None, None, None]], [[Block("minecraft:red_concrete"), Block("minecraft:purpur_stairs",facing="east",otherData="half=bottom,waterlogged=false,shape=inner_left"), None, Block("minecraft:purpur_slab",otherData="waterlogged=false,type=bottom")], [None, None, None, None], [None, None, None, None]]])


doorLeft=Model(
    size=ivec3( 1, 2, 1 ), blocks=[[[Block("minecraft:oak_door",facing="south",otherData="hinge=left,half=lower,powered=false,open=false")], [Block("minecraft:oak_door",facing="south",otherData="hinge=left,half=upper,powered=false,open=false")]]])

doorRight=Model(
    size=ivec3( 1, 2, 1 ), blocks=[[[Block("minecraft:oak_door",facing="south",otherData="hinge=right,half=lower,powered=false,open=false")], [Block("minecraft:oak_door",facing="south",otherData="hinge=right,half=upper,powered=false,open=false")]]])
