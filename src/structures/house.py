from typing import Dict, List, Optional
import random
from glm import ivec2, ivec3


from util.util import clamp, eprint

from mc.vectorUtil import UP, Area, Rect, Transform, addY, dropY, l1Distance, rectBetween
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine, placeRect, placeRectOutline
from mc.model import Model
from mc.worldData import WorldData

from agents.plot import Plot, Road
from agents.world import World

from structures.util import bottomToDoorTransform, get_random_wood_type
from structures.foundation import SolidFoundation
from structures.roof import BasicRoof
from structures.chimney import build_chimney
from structures.furniture.interior import Interior
from structures.markethouse.house_sign import get_house_sign

import models


# ==================================================================================================
# Constants
# ==================================================================================================


BLOCK_LENGTH      = 5 # Length of a single house block
FLOOR_HEIGHT      = 5 # Height of each house floor; distance between floors
BASE_HEIGHT       = 3 # Height of the house base, excluding blocks above door height
WALL_PROTRUSION   = 2 # Number of blocks that the wall extends outwards; thickness-1
CHIMNEY_EXTENSION = 1 # Number of blocks the chimney extends above the top of the roof

OAK = {"minecraft:spruce_log": "minecraft:oak_log", "minecraft:spruce_stairs": "minecraft:oak_stairs", "minecraft:spruce_fence": "minecraft:oak_fence", "minecraft:spruce_button": "minecraft:oak_button", "minecraft:spruce_wall_sign": "minecraft:oak_wall_sign", "minecraft:spruce_door": "minecraft:oak_door"}
BIRCH = {"minecraft:spruce_log": "minecraft:birch_log", "minecraft:spruce_stairs": "minecraft:birch_stairs", "minecraft:spruce_fence": "minecraft:birch_fence", "minecraft:spruce_button": "minecraft:birch_button", "minecraft:spruce_wall_sign": "minecraft:birch_wall_sign", "minecraft:spruce_door": "minecraft:birch_door"}
JUNGLE = {"minecraft:spruce_log": "minecraft:jungle_log", "minecraft:spruce_stairs": "minecraft:jungle_stairs", "minecraft:spruce_fence": "minecraft:jungle_fence", "minecraft:spruce_button": "minecraft:jungle_button", "minecraft:spruce_wall_sign": "minecraft:jungle_wall_sign", "minecraft:spruce_door": "minecraft:jungle_door"}
ACACIA = {"minecraft:spruce_log": "minecraft:acacia_log", "minecraft:spruce_stairs": "minecraft:acacia_stairs", "minecraft:spruce_fence": "minecraft:acacia_fence", "minecraft:spruce_button": "minecraft:acacia_button", "minecraft:spruce_wall_sign": "minecraft:acacia_wall_sign", "minecraft:spruce_door": "minecraft:acacia_door"}
DARK_OAK = {"minecraft:spruce_log": "minecraft:dark_oak_log", "minecraft:spruce_stairs": "minecraft:dark_oak_stairs", "minecraft:spruce_fence": "minecraft:dark_oak_fence", "minecraft:spruce_button": "minecraft:dark_oak_button", "minecraft:spruce_wall_sign": "minecraft:dark_oak_wall_sign", "minecraft:spruce_door": "minecraft:dark_oak_door"}


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_in_plot(itf: Interface, world: World, plot: Plot):
    """ Returns a rect representing the floor surface that was actually used. """

    bottomY = plot.height - BASE_HEIGHT # build the base "below the plot"
    transform, size, doorX = bottomToDoorTransform(plot.rect, plot.door - plot.rect.offset, bottomY)

    # This is the upper bound. We could make a smaller house too, of course.
    size_in_blocks_2D = (size - 2*WALL_PROTRUSION - 1) / (BLOCK_LENGTH-1)

    # Limit the ratio between length and width
    for axis in [0,1]:
        size_in_blocks_2D[axis] = min(size_in_blocks_2D[axis], 2 * size_in_blocks_2D[1-axis])

    if size_in_blocks_2D.x <= 0 or size_in_blocks_2D.y <= 0:
        eprint("house: plot too small!")
        return Rect()

    # Try to center the house in the plot on the x-axis, rather than placing at the far left
    x_offset = ((size.x - 2*WALL_PROTRUSION - 1) % (BLOCK_LENGTH-1)) // 2

    door_block_x = clamp(
        (doorX - WALL_PROTRUSION - 1 - x_offset) // (BLOCK_LENGTH-1),
        0, size_in_blocks_2D.x-1
    )

    height_in_blocks = random.randrange(1, min(size_in_blocks_2D.x, size_in_blocks_2D.y)+1)
    if height_in_blocks == 3 and random.getrandbits(1):
        height_in_blocks = 2 # Reduce the chance of a 3-high house

    transform @= Transform(ivec3(x_offset, 0, 0))

    itf.transform.push(transform)

    # Build house
    build_default(
        itf,
        world,
        Transform(),
        addY(size_in_blocks_2D, height_in_blocks),
        door_block_x,
        plot
    )

    # Extend porch to road
    porch_extension = l1Distance(plot.door, plot.road_edge) - 1
    porch_rect = Rect(ivec2(WALL_PROTRUSION + door_block_x * (BLOCK_LENGTH-1) + 1, -porch_extension), ivec2(3, porch_extension))
    placeArea(itf, porch_rect.toArea(BASE_HEIGHT-1, 1), Block("polished_andesite"))
    placeArea(itf, porch_rect.toArea(BASE_HEIGHT  , 7), Block("air"))

    itf.transform.pop(transform)

    corner1 = dropY(transform * addY(ivec2(x_offset + 1, 1)))
    corner2 = dropY(transform * addY(ivec2(x_offset + 1, 1) + size_in_blocks_2D * (BLOCK_LENGTH-1) + 2))
    return rectBetween(corner1, corner2)


def build_default(
    itf:        Interface,
    world: World,
    transform:  Transform,
    size:       ivec3, # In house-blocks, not minecraft blocks!
    doorX:      int,
    plot:       Plot
):
    wood = get_random_wood_type(world.world_data)

    if wood == "oak":
        substitutions = OAK
    elif wood == "birch":
        substitutions = BIRCH
    elif wood == "jungle":
        substitutions = JUNGLE
    elif wood == "acacia":
        substitutions = ACACIA
    elif wood == "dark_oak":
        substitutions = DARK_OAK
    else:
        substitutions = {}

    build(
        itf                  = itf,
        world                = world,
        transform            = transform,
        size                 = size,
        door_block_x         = doorX,
        wall_models          = [models.wall3Sign, models.wall3Window],
        wall_models_base     = [models.wall3Base],
        floor_block          = Block(f"{wood}_planks"),
        porch_block          = Block("polished_andesite"),
        roof_main_block_name = f"{wood}_stairs",
        substitutions        = substitutions,
        plot                 = plot,
        wood                 = wood,
    )


def build(
    itf:                  Interface,
    world:                World,
    transform:            Transform,
    size:                 ivec3, # In house-blocks, not minecraft blocks!
    door_block_x:         int,
    wall_models:          List[Model],
    wall_models_base:     Optional[List[Model]],
    floor_block:          Block,
    porch_block:          Block,
    roof_main_block_name: str,
    substitutions:        Dict[str, str],
    plot:                 Plot,
    wood:                 str,
):
    size2D = dropY(size)
    main_rect = Rect(ivec2(0, WALL_PROTRUSION), dropY(size)*(BLOCK_LENGTH-1)+1)

    # Move so that the wall protrusions do not stick out of our local build area
    full_transform = transform @ Transform(ivec3(WALL_PROTRUSION, 0, 0))

    itf.transform.push(full_transform)

    # Clear the area
    placeArea(
        itf,
        main_rect.dilated(1).toArea(BASE_HEIGHT if wall_models_base else 0, size.y * FLOOR_HEIGHT),
        Block("air")
    )

    # If base models are provided, build the base and translate up
    if wall_models_base:
        _buildWalls(itf, size2D, wall_models_base)
        itf.transform.push(Transform(ivec3(0, BASE_HEIGHT, 0)))

    # Build the floors
    for y in range(size.y + 1):
        itf.transform.push(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))
        _buildFloor(itf, size2D, floor_block)
        if y != size.y: # Don't build walls or furniture for the roof floor
            _buildWalls(itf, size2D, wall_models, substitutions)
            ladder_dummy = Rect(ivec2(2,0), ivec2(1,2))
            dummy_furniture = [ladder_dummy]
            if y == 0:
                models.wall3Door.build(itf, Transform(ivec3(door_block_x*(BLOCK_LENGTH-1), 0, 0)), substitutions=substitutions)
                door_dummy = Rect(ivec2(door_block_x*(BLOCK_LENGTH-1), 0), ivec2(1,2))
                _buildHouseNumberSign(itf, world, door_block_x, plot, wood)
                dummy_furniture.append(door_dummy)
            _buildFurniture(itf, size2D, world.world_data, dummy_furniture)
        itf.transform.pop(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))

    # Build ladder
    ladder_start = ivec3(4,0,3)
    ladder_end = ladder_start + UP * size.y * (BASE_HEIGHT + 1)
    placeLine(itf, ladder_start, ladder_end, Block("ladder", facing="south"))


    # Build the porch
    placeArea(itf, Area(ivec3(door_block_x*(BLOCK_LENGTH-1) + 1, -1, 0), ivec3(3, 1, 3)), porch_block)

    # Build roof
    roof = BasicRoof(
        block_main_outer     = Block(roof_main_block_name, facing="south"),
        block_main_outer_rim = Block("stone_brick_stairs", facing="south"),
        block_main_inner     = Block(roof_main_block_name, facing="north", otherData="half=top"),
        block_main_inner_rim = Block("stone_brick_stairs", facing="north", otherData="half=top"),
        block_below_top      = Block("stone_bricks"),
        block_top            = Block("stone_brick_slab"),
        block_side_wall      = Block("white_terracotta"),
    )
    roof.build(itf, main_rect, size.y * FLOOR_HEIGHT, vertical=True)

    # Remove the buttons around the roof
    placeRectOutline(itf, main_rect.dilated(2), size.y * FLOOR_HEIGHT - 1, Block("air"))

    # Build chimney
    chimney_x_offset = random.choice([-3,-2,2,3])
    roof_height = main_rect.size.x//2
    chimney_y = size.y * FLOOR_HEIGHT + roof_height - abs(chimney_x_offset)
    build_chimney(
        itf,
        ivec3(main_rect.middle.x + chimney_x_offset, chimney_y, main_rect.end.y-2),
        abs(chimney_x_offset) + 1 + CHIMNEY_EXTENSION
    )

    # Build foundation
    foundation = SolidFoundation(Block(7 * ["stone_bricks"] + ["cracked_stone_bricks"]))
    foundation.build(itf, world.world_data, main_rect.dilated(WALL_PROTRUSION), -BASE_HEIGHT-1)

    # Undo base translation
    if wall_models_base:
        itf.transform.pop(Transform(ivec3(0, BASE_HEIGHT, 0)))

    itf.transform.pop(full_transform)


def _buildHouseNumberSign(itf: Interface, world: World, door_block_x: int, plot: Plot, wood: str):
    road: Road = world.roads[plot.road_id - 1]
    t = ivec3(door_block_x*(BLOCK_LENGTH-1) + 2, 2, 2)
    sign = get_house_sign(road, plot, world.world_data, wood)
    itf.placeBlock(t, sign)


def _buildWalls(itf: Interface, size: ivec2, wall_models: List[Model], substitutions: Optional[Dict[str, str]] = None):
    # Build walls
    for _ in range(2):  # East/South, then West/North
        for _ in range(size.x):
            model = random.choice(wall_models)
            model.build(itf, substitutions=substitutions)
            itf.transform.push(Transform(ivec3(BLOCK_LENGTH-1,0,0)))
        _rotate(itf)

        for _ in range(size.y):
            model = random.choice(wall_models)
            model.build(itf, substitutions=substitutions)
            itf.transform.push(Transform(ivec3(BLOCK_LENGTH-1,0,0)))
        _rotate(itf)


def _rotate(itf: Interface):
    itf.transform.push(Transform(
        ivec3(WALL_PROTRUSION, 0, WALL_PROTRUSION),
        1
    ))


def _buildFloor(itf: Interface, size: ivec2, floor_block: Block):
    transform = Transform(ivec3(1, -1, WALL_PROTRUSION+1))
    itf.transform.push(transform)

    # Floor
    placeRect(itf, Rect(size = size*(BLOCK_LENGTH-1) - 1), 0, floor_block)
    itf.transform.pop(transform)


def _buildFurniture(itf: Interface, size: ivec2, world_data: WorldData, dummy_furniture = List[Rect]):
    transform = Transform(ivec3(1, -1, WALL_PROTRUSION+1))
    itf.transform.push(transform)

    floor_rect = Rect(size = size*(BLOCK_LENGTH-1) - 1)
    floor_rect.erode(1)
    area = Area(offset = addY(floor_rect.offset, 1), size = addY(floor_rect.size, FLOOR_HEIGHT))
    wood_type = get_random_wood_type(world_data)
    interior = Interior(area, wood_type, dummy_furniture=dummy_furniture)
    interior.build(itf, area)

    itf.transform.pop(transform)
