#!/usr/bin/env python3

import sys
from dataclasses import dataclass
from typing import List
import math
import random
import numpy as np

from gdpc import interface
from gdpc import worldLoader

from gdpcUtil import getBuildArea, getWorldSlice
from block import Block
from vectorInterface import VectorInterface as VInterface
import vectorGeometry as vgeometry

from vectors import Vec2, Vec3, perpendicular_vec2, vec2, vec3, vec3_with, dropY, addY, Transform, Rect, Area
from house import House

import models

# ==================================================================================================
# Constants
# ==================================================================================================

TILE_LENGTH = 7
TILE_HEIGHT = 6

# Sizes are in tiles
MAIN_SHAPE_LENGTH_MIN = 2#1
MAIN_SHAPE_LENGTH_MAX = 4
MAIN_SHAPE_HEIGHT_MAX = 2
SIDE_SHAPE_PROTRUSION_FACTOR_MAX = .51

# Maps length to (width, height) options
MAIN_SHAPE_WIDTH_HEIGHT_OPTIONS = {
    1: [ (1,1) ],
    2: [ (1,1), (2,1), (2,2) ],
    3: [ (2,1), (2,2) ],
    4: [ (2,1), (2,2) ],
}

WINDOW_CHANCE = 0.5
FURNITURE_CHANCE = 0.65

@dataclass
class Palette:
    foundation:  str
    floor0:      str
    floor:       str
    wall0:       str
    wall:        str
    wallRoof:    str
    frame:       str
    frameStairs: str
    roofStairs:  str
    roofSlab:    str
    roofBlock:   str
    door:        str
    window:      str
    porchFloor:  str

PALETTE = Palette(
    foundation  = ["stone", "andesite", "cobblestone", "mossy_cobblestone", "polished_andesite"],
    floor0      = "spruce_planks",
    floor       = "spruce_planks",
    wall0       = ["stone","andesite", "cobblestone", "stone_bricks", "cracked_stone_bricks", "polished_andesite"],
    wall        = "smooth_sandstone",
    wallRoof    = "smooth_sandstone",
    frame       = "stripped_spruce_wood",
    frameStairs = "spruce_stairs",
    roofStairs  = "dark_oak_stairs",
    roofSlab    = "dark_oak_slab",
    roofBlock   = "dark_oak_planks",
    door        = "spruce_door",
    window      = "glass",
    porchFloor  = ["grass_block", "grass_path", "grass_path"]
)

FURNITURE_LIST=[
    models.bookshelf,
    models.smallTable,
    models.largeTable,
    models.carpet1,
    models.jukebox,
    models.plant,
    models.couch,
    models.floorLamp,
    models.ceilingLamp,
    models.workplace,
    models.barrels,
    models.enchanter,
]

# ==================================================================================================
# Computed constants
# ==================================================================================================

TILE_FLOOR_SIZE = vec2(TILE_LENGTH, TILE_LENGTH)
TILE_SIZE = addY(TILE_FLOOR_SIZE, TILE_HEIGHT)
HALF_TILE_FLOOR_SIZE = TILE_FLOOR_SIZE // 2

SIDE_SHAPE_PROTRUSION_MAX_MAX = math.ceil(MAIN_SHAPE_LENGTH_MAX * SIDE_SHAPE_PROTRUSION_FACTOR_MAX)
HOUSE_LENGTH_MAX = math.ceil(MAIN_SHAPE_LENGTH_MAX + 2*SIDE_SHAPE_PROTRUSION_MAX_MAX)
HOUSE_FLOOR_SIZE_MAX = vec2(HOUSE_LENGTH_MAX, HOUSE_LENGTH_MAX)
HOUSE_SIZE_MAX = addY(HOUSE_FLOOR_SIZE_MAX, MAIN_SHAPE_HEIGHT_MAX)


def floorTilesToBlocks(tiles):
    """ Works for both scalars and 2D vectors, but NOT for heights (use floorsToBlocks or tilesToBlocks) """
    return tiles * (TILE_LENGTH - 1) + 1

def floorsToBlocks(floors: int):
    return floors * (TILE_HEIGHT - 1) + 1

def tilesToBlocks(tiles: Vec3):
    return tiles * (TILE_SIZE - 1) + 1


HOUSE_BLOCK_LENGTH_MAX = floorTilesToBlocks(HOUSE_LENGTH_MAX)
HOUSE_FLOOR_BLOCK_SIZE_MAX = floorTilesToBlocks(HOUSE_FLOOR_SIZE_MAX)

AIR = ["minecraft:air", "minecraft:cave_air", "minecraft:void_air"]
FLUIDS = ["minecraft:water", "minecraft:lava"]
GRASS = ["minecraft:grass", "minecraft:tall_grass"]
FLOWERS = ["minecraft:dandelion", "minecraft:poppy", "minecraft:blue_orchid", "minecraft:allium", "minecraft:azure_bluet", "minecraft:red_tulip", "minecraft:orange_tulip", "minecraft:white_tulip", "minecraft:pink_tulip", "minecraft:oxeye_daisy", "minecraft:cornflower", "minecraft:lily_of_the_valley", "minecraft:wither_rose", "minecraft:sunflower", "minecraft:lilac", "minecraft:peony", "minecraft:rose_bus"]
LEAVES = ["minecraft:jungle_leaves", "minecraft:oak_leaves", "minecraft:spruce_leaves", "minecraft:dark_oak_leaves", "minecraft:acacia_leaves", "minecraft:birch_leaves", "minecraft:azalea_leaves", "minecraft:flowering_azalea_leaves"]
FOILAGE = GRASS + FLOWERS + LEAVES + ["minecraft:vine"]

# ==================================================================================================
# Implementation
# ==================================================================================================

# --------------------------------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------------------------------

def generateMainShape(house: House):
    length = random.randint(MAIN_SHAPE_LENGTH_MIN, MAIN_SHAPE_LENGTH_MAX)
    width, height = random.choice(MAIN_SHAPE_WIDTH_HEIGHT_OPTIONS[length])
    size = vec3(length, height, width)

    print(f"Main shape size: {size}")

    side_shape_protrusion_max = math.floor(length * SIDE_SHAPE_PROTRUSION_FACTOR_MAX)

    # Add 1 tile margin (besides for side shapes) for neighbor checking purposes
    floorOffsetMin = vec2(0, side_shape_protrusion_max) + vec2(1, 1)
    floorOffsetMax = HOUSE_FLOOR_SIZE_MAX - dropY(size) - vec2(0, side_shape_protrusion_max) - 1

    offset = vec3(
        random.randint(floorOffsetMin[0], floorOffsetMax[0]),
        1, # 1 tile margin in the Y direction
        random.randint(floorOffsetMin[1], floorOffsetMax[1]),
    )

    house.mainShape = Area(offset, size)

    for t in house.mainShape.inner():
        house.tile(t).inside = True


def generateSideShape(house: House):
    protrusion_max = math.floor(house.mainShape.size[0] * SIDE_SHAPE_PROTRUSION_FACTOR_MAX)
    width_max = min(house.mainShape.size[2], house.mainShape.size[0] - 1)
    height_max = house.mainShape.size[1]

    if protrusion_max == 0:
        house.sideShape = None
        return

    protrusion = random.randint(1, protrusion_max)
    width      = random.randint(1, width_max)
    height     = random.randint(1, height_max)

    x = random.randint(0, house.mainShape.size[0] - width - 1) # -1 to leave space for the door

    house.sideShape = Area(
        vec3(house.mainShape.offset[0] + x, 1, house.mainShape.offset[2] - protrusion),
        vec3(width, height, protrusion)
    )
    for t in house.sideShape.inner():
        house.tile(t).inside = True


def generateDoor(house: House):
    candidates = []
    print(house.mainShape.begin()[0], house.mainShape.end()[0])
    for x in range(house.mainShape.begin()[0], house.mainShape.end()[0]):
        if x in range(house.sideShape.begin()[0], house.sideShape.end()[0]):
            candidates.append(vec3(x, 1, house.sideShape.offset[2]))
        else:
            candidates.append(vec3(x, 1, house.mainShape.offset[2]))

    house.door = random.choice(candidates)
    house.tile(house.door).furnitureBlocked = True
    print(f"Door at: {house.door}")


def generateStaircase(house: House):
    # Hardcoded at top right
    x  = house.mainShape.begin()[0]
    z1 = house.mainShape.end()[2] - 1
    z0 = z1 - 1
    house.tiles[1][x][z0].staircase0 = True
    house.tiles[1][x][z1].staircase1 = True
    house.tiles[1][x][z0].furnitureBlocked = True
    house.tiles[1][x][z1].furnitureBlocked = True
    house.tiles[2][x][z0].furnitureBlocked = True
    house.tiles[2][x][z1].furnitureBlocked = True


def generateBed(house: House):
    y = house.mainShape.size[1]
    candidates = []
    for x in range(house.size[0]):
        for z in range(house.size[2]):
            t = vec3(x, y, z)
            if house.tile(t).inside and not house.tile(t).furnitureBlocked:
                candidates.append(t)
    t = random.choice(candidates)
    house.tile(t).bed = True
    house.tile(t).furnitureBlocked = True


def generateHouse():
    print("Generating house")

    house = House(HOUSE_SIZE_MAX + 2)

    generateMainShape(house)
    generateSideShape(house)
    generateDoor(house)
    if house.mainShape.size[1] >= 2:
        generateStaircase(house)
    generateBed(house)

    return house

# --------------------------------------------------------------------------------------------------
# Building
# --------------------------------------------------------------------------------------------------

def findHouseFloorOffset(worldSlice: worldLoader.WorldSlice, worldSliceArea: Area):
    """
    Returns the begin of the area in which the house should be built, relative to the world slice.
    The Y coordinate is set to the (relative) floor Y, even though we may want to build below it.
    """

    stddev_similarity_threshold = 0.0001
    best_stddev = float("inf")
    candidates = []

    heightmap = worldSlice.heightmaps["MOTION_BLOCKING_NO_LEAVES"]

    for x in range(worldSliceArea.size[0] - HOUSE_BLOCK_LENGTH_MAX):
        for z in range(worldSliceArea.size[2]+1 - HOUSE_BLOCK_LENGTH_MAX): # +1 foor the door foundation
            heightmapSlice = heightmap[x:x+HOUSE_BLOCK_LENGTH_MAX, z:z+HOUSE_BLOCK_LENGTH_MAX]
            stddev = np.std(heightmapSlice)

            def getOffset(x=x, z=z, heightmapSlice=heightmapSlice):
                absoluteY = math.ceil(np.mean(heightmapSlice))
                return vec3(x, absoluteY - worldSliceArea.offset[1] - 1, z)

            if abs(stddev - best_stddev) < stddev_similarity_threshold:
                candidates.append(getOffset())
            elif stddev < best_stddev:
                best_stddev = stddev
                candidates = [getOffset()]

    return random.choice(candidates)


def buildFramePillar(vitf: VInterface, offset: Vec3, stairsOffsets: List[Vec3]):
    vgeometry.placeLine(offset + vec3(0,1,0), offset + vec3(0, TILE_HEIGHT - 1, 0), Block(PALETTE.frame), vitf=vitf)
    for stairOffset in stairsOffsets:
        vitf.placeBlock(offset + stairOffset + vec3(0, TILE_HEIGHT - 2, 0), Block(PALETTE.frameStairs, facing=-stairOffset, otherData="half=top"))


def buildRoof(vitf: VInterface, t: Transform, size: Vec3, joinRightEnd: bool = False, isLow = False):
    """ Pass the bottom left floor corner and size of the shape to build a roof on as arguments. """

    blockSize = tilesToBlocks(size)
    yTransform = Transform(vec3(0, blockSize[1], 0))

    vitf.transform.push(t)
    vitf.transform.push(yTransform)

    # Build main roof segment
    blockWidth = blockSize[2] + 2
    halfBlockWidth = blockWidth // 2
    for x in range(-1, blockSize[0] + (0 if joinRightEnd else 1)):
        for dz in range(1, halfBlockWidth + 1):
            for z_sign in [-1, 1]:
                blockVec = vec3(
                    x,
                    -1 + halfBlockWidth - dz,
                    -1 + halfBlockWidth + z_sign*dz,
                )
                vitf.placeBlock(blockVec, Block(PALETTE.roofStairs, facing=vec3(0, 0, -z_sign)), replace=AIR + FLUIDS + FOILAGE)
                if dz != halfBlockWidth:
                    vitf.placeBlock(blockVec - vec3(0, 1, 0), Block(PALETTE.roofStairs, facing=vec3(0, 0, z_sign), otherData="half=top"), replace=AIR + FLUIDS + FOILAGE)
        blockVec = vec3(
            x,
            -2 + halfBlockWidth,
            -1 + halfBlockWidth,
        )
        vitf.placeBlock(blockVec, Block(PALETTE.roofBlock), replace=AIR + FLUIDS + FOILAGE)
        vitf.placeBlock(blockVec + vec3(0, 1, 0), Block(PALETTE.roofSlab), replace=AIR + FLUIDS + FOILAGE)

    # Build roof side walls
    for x in [1] + ([] if joinRightEnd else [blockSize[0] - 2]):
        for dz in range(0, halfBlockWidth - 1):
            for z_sign in [-1, 1]:
                for y in range(0, halfBlockWidth - 1 - dz):
                    blockVec = vec3(
                        x,
                        y,
                        -1 + halfBlockWidth + z_sign*dz,
                    )
                    vitf.placeBlock(blockVec, Block(PALETTE.wallRoof))

    # Optionally add T-piece at right end.
    # We just overwrite what is already there.
    if joinRightEnd and not isLow:
        if size[2] == 1:
            models.roofSmallT.buildAt(
                vec3(blockSize[0] - 1, 0, 0) - 1, vitf=vitf,
                substitutions={
                    "minecraft:stone_brick_stairs": PALETTE.roofStairs,
                    "minecraft:stone_brick_slab": PALETTE.roofSlab,
                    "minecraft:stone_bricks": PALETTE.roofBlock
                },
            )
        elif size[2] == 2:
            models.roofLargeT.buildAt(
                vec3(blockSize[0] - 1, 0, 0) - 1, vitf=vitf,
                substitutions={
                    "minecraft:stone_brick_stairs": PALETTE.roofStairs,
                    "minecraft:stone_brick_slab": PALETTE.roofSlab,
                    "minecraft:stone_bricks": PALETTE.roofBlock
                },
            )

    vitf.transform.pop(yTransform)
    vitf.transform.pop(t)


def buildHouse(house: House, worldSlice: worldLoader.WorldSlice, worldSliceArea: Area, vitf: VInterface, floorY: int):
    floorYTransform = Transform(vec3(0, floorY, 0))
    vitf.transform.push(floorYTransform)

    # Transforming to global coordinates and then to "world slice coordinates" is rather convoluted.
    # This probably needs a refactor.
    # localToWorldSlice = vitf.transform.compose(Transform(-worldSliceArea.offset))
    # worldSliceToLocal = Transform().composeInv(localToWorldSlice)

    # Build tiles
    for tileY in range(house.size[1]):
        for tileX in range(house.size[0]):
            for tileZ in range(house.size[2]):
                t = vec3(tileX, tileY, tileZ)

                if not house.tile(t).inside:
                    continue

                def neighbor(n: Vec3):
                    return house.tile(t + n)

                def wall_indent(n: Vec2):
                    return 0 if neighbor(addY(n)).inside else 1

                def wall_indent_vec(n: Vec2):
                    return vec2(wall_indent(vec2(n[0], 0)), wall_indent(vec2(0, n[1])))

                def wall_indent_vec_directed(n: Vec2):
                    return wall_indent_vec(n) * -n

                # t - 1 for the 1-tile margins, -1 to fix a TILE_HEIGHT-related off-by-one.
                blockVec = tilesToBlocks(t - 1) + vec3(0, -1, 0)

                floorFirst = blockVec + addY(wall_indent_vec_directed(vec2(-1, -1)))
                floorLast  = blockVec + addY(wall_indent_vec_directed(vec2( 1,  1)) + TILE_LENGTH - 1)

                if tileY == 1:
                    # Clear space
                    clearTopY = min(worldSliceArea.size[1] - 1 - floorY, 3*TILE_HEIGHT + 2)
                    vgeometry.placeCuboid(floorFirst + vec3(0,1,0), floorLast + vec3(0, clearTopY, 0), Block("air"), vitf=vitf)

                    # Foundation
                    for v2D in Rect(dropY(blockVec), TILE_FLOOR_SIZE).inner():
                        v = addY(v2D, 0)
                        vitf.placeBlock(v, Block(PALETTE.foundation), replace=AIR + FLUIDS + FOILAGE)

                        # wsv = localToWorldSlice.mul(v)
                        # bottomYglobal = worldSlice.heightmaps["OCEAN_FLOOR"][wsv[0]][wsv[2]]
                        # bottomYws = bottomYglobal - worldSliceArea.offset[1]
                        # bottomYlocal = vitf.transform.mulInv(vec3(0, bottomYws, 0))[1] # Again, this is convoluted.

                        # I can't get this to work, and I'm running out of time. Let's just extend the foundation, say, 20 blocks down.
                        bottomYlocal = -20

                        bottomYlocal = max(bottomYlocal, worldSliceArea.offset[1] - floorY)
                        vgeometry.placeCuboid(v + vec3(0,-1,0), addY(v2D, bottomYlocal), Block(PALETTE.foundation), vitf=vitf)

                # Floor
                vgeometry.placeCuboid(floorFirst, floorLast, Block(PALETTE.floor0 if tileY == 1 else PALETTE.floor), vitf=vitf)

                # Ceiling
                vgeometry.placeCuboid(floorFirst + vec3(0, TILE_HEIGHT - 1, 0), floorLast + (0, TILE_HEIGHT - 1, 0), Block(PALETTE.floor), vitf=vitf)

                # Outer walls
                wallBlockName = PALETTE.wall0 if tileY == 1 else PALETTE.wall
                for n, r in [(vec2(-1,0), 3), (vec2(0,-1), 0), (vec2(1,0), 1), (vec2(0,1), 2)]:
                    if not neighbor(addY(n)).inside:
                        perp = perpendicular_vec2(n)
                        # Main wall
                        first = blockVec + addY((n + 1)*HALF_TILE_FLOOR_SIZE - perp*HALF_TILE_FLOOR_SIZE + wall_indent_vec_directed(-perp) - n, 0)
                        last  = blockVec + addY((n + 1)*HALF_TILE_FLOOR_SIZE + perp*HALF_TILE_FLOOR_SIZE + wall_indent_vec_directed( perp) - n, TILE_HEIGHT - 1)
                        vgeometry.placeCuboid(first, last, Block(wallBlockName), vitf=vitf)
                        first = blockVec + addY((n + 1)*HALF_TILE_FLOOR_SIZE + perp*(HALF_TILE_FLOOR_SIZE-1) - n, 1)
                        if not (r == 0 and (house.door == t).all()) and random.random() < WINDOW_CHANCE:
                            models.wallWindow.buildAt(
                                Transform(first, rotation=r), vitf=vitf,
                                substitutions={"minecraft:glass": PALETTE.window}
                            )
                        # Horizontal frame
                        first = blockVec + addY((n + 1)*HALF_TILE_FLOOR_SIZE - perp*HALF_TILE_FLOOR_SIZE + perp, TILE_HEIGHT - 1)
                        last  = blockVec + addY((n + 1)*HALF_TILE_FLOOR_SIZE + perp*HALF_TILE_FLOOR_SIZE - perp, TILE_HEIGHT - 1)
                        vgeometry.placeCuboid(first, last, Block(PALETTE.frame, axis=addY(perp)), vitf=vitf)

                # Frame pillars
                for nx in [-1,1]:
                    for nz in [-1,1]:
                        n = vec2(nx, nz)
                        if not neighbor(addY(n)).inside:
                            stairsOffsets = [
                                vec3(nx, 0, 0) if neighbor(vec3(nx, 0, 0)).inside else vec3(0, 0, -nz),
                                vec3(0, 0, nz) if neighbor(vec3(0, 0, nz)).inside else vec3(-nx, 0, 0),
                            ]
                            buildFramePillar(vitf, blockVec + addY((n+1) * HALF_TILE_FLOOR_SIZE, 0), stairsOffsets)

    # Build door
    blockVec = tilesToBlocks(house.door - 1) + vec3(1, -5, -2)
    models.wallDoor.buildAt(
        blockVec, vitf=vitf,
        substitutions={
            "minecraft:stone_bricks": PALETTE.foundation,
            "minecraft:oak_planks": PALETTE.porchFloor,
            "minecraft:oak_door": PALETTE.door,
        }
    )

    # Build main shape roof
    buildRoof(vitf, Transform(tilesToBlocks(house.mainShape.offset - 1) + vec3(0, -1, 0)), house.mainShape.size)

    # Build side shape roof
    if house.sideShape is not None:
        transposedSideShapeSize = vec3(house.sideShape.size[2], house.sideShape.size[1], house.sideShape.size[0])
        buildRoof(vitf, Transform(tilesToBlocks(house.sideShape.offset - 1 + vec3(house.sideShape.size[0], 0, 0)) + vec3(0, -1, 0), rotation=1), transposedSideShapeSize, joinRightEnd=True, isLow=(house.sideShape.size[1] < house.mainShape.size[1]))

    # Build furniture
    for tileY in range(house.size[1]):
        for tileX in range(house.size[0]):
            for tileZ in range(house.size[2]):
                t = vec3(tileX, tileY, tileZ)

                if not house.tile(t).inside:
                    continue

                blockVec = tilesToBlocks(t - 1)

                # Staircase
                if house.tile(t).staircase1:
                    models.staircase.buildAt(Transform(blockVec + addY(TILE_FLOOR_SIZE - 3) + vec3(1,0,0), rotation=2), vitf=vitf)

                # Bed
                elif house.tile(t).bed:
                    rotation = random.randint(0, 3)
                    offset = vec3(
                        TILE_LENGTH-2 if rotation in [1, 2] else 1,
                        0,
                        TILE_LENGTH-2 if rotation in [2, 3] else 1,
                    )
                    models.bed.buildAt(Transform(blockVec + offset, rotation), replace=AIR, vitf=vitf)

                # Other furniture
                elif not house.tile(t).furnitureBlocked and random.random() < FURNITURE_CHANCE:
                    furniture = random.choice(FURNITURE_LIST)
                    rotation = random.randint(0, 3)
                    offset = vec3(1, 0, 1) + vec3(
                        0 if furniture.size[0] == TILE_LENGTH-2 else random.randint(1, TILE_LENGTH-3 - furniture.size[0]),
                        0,
                        0 if furniture.size[2] == TILE_LENGTH-2 else random.randint(1, TILE_LENGTH-3 - furniture.size[2]),
                    ) + vec3(
                        (TILE_LENGTH-3 if furniture.size[0] == TILE_LENGTH-2 else TILE_LENGTH-5) if rotation in [1, 2] else 0,
                        0,
                        (TILE_LENGTH-3 if furniture.size[2] == TILE_LENGTH-2 else TILE_LENGTH-5) if rotation in [2, 3] else 0,
                    )
                    furniture.buildAt(Transform(blockVec + offset, rotation), replace=AIR, vitf=vitf)

    vitf.transform.pop(floorYTransform)


def buildHouseAt(house: House, worldSlice: worldLoader.WorldSlice, worldSliceArea: Area, houseFloorOffset: Vec3, rotation: int):
    absoluteHouseArea = Area(
        worldSliceArea.offset + vec3_with(houseFloorOffset, y=0),
        addY(HOUSE_FLOOR_BLOCK_SIZE_MAX, y=worldSliceArea.size[1])
    )
    floorY = houseFloorOffset[1]

    print(f"Building house in {absoluteHouseArea}, with floor at Y={floorY}")
    print(f"Rotation={rotation}")

    vitf = VInterface(
        transform = Transform(
            translation = absoluteHouseArea.offset + vec3(
                absoluteHouseArea.size[0] - 1 if rotation in [1, 2] else 0,
                0,
                absoluteHouseArea.size[2] - 1 if rotation in [2, 3] else 0,
            ),
            rotation = rotation
        )
    )

    buildHouse(house, worldSlice, worldSliceArea, vitf, floorY)


def generateAndBuildHouseAt(worldSlice: worldLoader.WorldSlice, worldSliceArea: Area, houseFloorOffset: Vec3):
    house = generateHouse()

    rotation = random.randint(0, 3)
    buildHouseAt(house, worldSlice, worldSliceArea, houseFloorOffset, rotation)


def main():
    buildArea = getBuildArea()
    print(f"Build area: {buildArea}")

    # I'm not entirely sure why the +2 is necessary, but it is.
    if np.any(dropY(buildArea.size) < HOUSE_FLOOR_BLOCK_SIZE_MAX + 2):
        print(
            f"The build area floor is too small. It has size {dropY(buildArea.size)}, but should have at least size {HOUSE_FLOOR_BLOCK_SIZE_MAX + 2}"
        )
        sys.exit(1)

    worldSlice = getWorldSlice(buildArea)

    houseFloorOffset = findHouseFloorOffset(worldSlice, buildArea)
    generateAndBuildHouseAt(worldSlice, buildArea, houseFloorOffset)


if __name__ == '__main__':
    main()
