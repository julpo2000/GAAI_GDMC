from util.util import filledList
from typing import Union, Optional, List
from dataclasses import dataclass

from gdpc.vector_tools import Vec3iLike
from glm import ivec3

from gdpc.model import Model as NewModel
from gdpc.block import Block as NewBlock

import models
import structures.cellulair_structure.cell_models



@dataclass
class Block:
    name:      Union[str, List[str]] = "minecraft:stone"
    axis:      Optional[str]         = None
    facing:    Optional[str]         = None
    otherData: Optional[str]         = None
    nbt:       Optional[str]         = None # Excluding the outer braces
    needs_late_placement: bool       = False # Whether the block needs to be placed after its neighbors


@dataclass
class OldModel:
    def __init__(self, size: ivec3, blocks: Optional[List[List[List[Optional[Block]]]]] = None):
        self.size = size
        if blocks is not None:
            self.blocks = blocks
        else:
            self.blocks = filledList(size.x, filledList(size.y, filledList(size.z, None)))

    size:   ivec3
    blocks: List[List[List[Optional[Block]]]]



def convert_block(old_block: Block) -> Union[NewBlock, None]:
    if not old_block:
        return None

    states = {}

    if old_block.axis:
        states["axis"] = old_block.axis
    if old_block.facing:
        states["facing"] = old_block.facing

    if old_block.otherData:
        more_states = old_block.otherData.split(",")
        for state in more_states:
            split_state = state.split("=")
            state_name = split_state[0]
            state_state = split_state[1]

            states[state_name] = state_state

    # if "_door" in old_block.name:
    #     # print(old_block.name)
    #     if states["half"] == "upper":
    #         # print("REMOVED DOOR HALF")
    #         return None

    return NewBlock(id=old_block.name, states=states)


def setBlock(self, position: Vec3iLike, block: Optional[Block]):
    """Sets the block at [vec] to [block]"""
    self._blocks[(position[0] * self._size.y + position[1]) * self._size.z + position[2]] = block


def update_model(old_model: OldModel) -> NewModel:
    new_model = NewModel(size=old_model.size)

    for x in range(old_model.size.x):
        for y in range(old_model.size.y):
            for z in range(old_model.size.z):
                block = convert_block(old_model.blocks[x][y][z])
                new_model.setBlock(ivec3(x, y, z), block)

    return new_model


# all_models = "testShape, doorLeft, doorRight, lampPostSmall, lampPostLargeA, lampPostLargeB, lampPostLargeC, lampPostLargeD, wall3Sign, wall3Window, wall3Door, wall3Base, stairs, scarecrow, watchtower_base, watchtower_middle, watchtower_top, acacia_tree1, acacia_tree2, oak_tree1, birch_tree1, spruce_tree1, fishing_platform, church_main_wall_top, church_main, church_main_wall_side, church_main_arch, church_roof_side, church_roof_side_arch, church_roof_side_wall, church_roof_top, church_roof_top_wall, church_roof_top_arch, church_roof_top_roofing, church_roof_top_cross, church_roof_side_corner, church_door, church_roof_side_inner_arch, church_roof_top_inner, park_lantern, church_floor, church_chairs, church_podium, simple_wall_tower_bottom, simple_wall_tower_ring, simple_wall_tower_top, small_flag, wheelbarrow, well, ship_main, ship_ladder, ship_stern, ship_bow, ship_cannon, ship_sail, ship_crowsnest, fountainA, fountainA_alt, fountainB, fountainB_alt, fountainB_compact, fountainB_compact_alt, balloon, chimney_top".split(', ')
# cell_house_models = "plain_wall,windowed_wall,vertical_striped_window_wall,striped_wall,vertical_striped_wall,cross_pattern_wall,door_wall,ladder_wall_bottom,ladder_wall_top,ladder_wall_middle,vertical_striped_ladder_wall_bottom,vertical_striped_ladder_wall_middle,vertical_striped_ladder_wall_top,indoor_wall1,indoor_wall2,indoor_wall3,indoor_door_wall,floor1,rfq_end_end,rfq_roof_end,rfq_wall_end,rfq_end_wall,rfq_end_wall_corner2,rfq_wall_wall,rfq_wall_roof,rfq_roof_roof,rfq_roof_wall,rfq_end_roof,rfq_end_roof_corner,rfq_roof_roof_corner,rfq_roof_end_corner0,rfq_roof_end_corner1,rfq_end_end_corner1,rfq_end_end_corner0".split(',')
#
#
# for model_name in cell_house_models:
#     model = getattr(structures.cellulair_structure.cell_models, model_name)
#     new_model = update_model(model)
#     print(f"{model_name}={new_model}")
#
