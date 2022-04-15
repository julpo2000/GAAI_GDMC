#! /usr/bin/python3
"""### Generate an example village.

The source code of this module contains examples for:
* Retrieving the build area
* Basic heightmap functionality
* Single block placement
* Batch block placement

It is not meant to be imported.
"""

import random
import interfaceUtils
import mapUtils
from WorldPosition import WorldPosition, WorldVolume
from analyse_area import find_build_area
from worldLoader import WorldSlice
from House import House

# /setbuildarea -100 50 -100 100 100 100
# x position, z position, x size, z size
# area = (-150, -150, 300, 300)  # default build area
build_area = interfaceUtils.requestBuildArea()
area = (build_area["xFrom"], build_area["zFrom"], build_area["xTo"] - build_area["xFrom"], build_area["zTo"] - build_area["zFrom"], )
print(area)


def height_at(x, z):
    """Access height using local coordinates."""
    # Warning:
    # Heightmap coordinates are not equal to world coordinates!
    return heightmap[(x - area[0], z - area[1])]


def set_block(position, block):
    if block == "none":
        return
    interfaceUtils.setBlock(position.x, position.y, position.z, block)


def get_block(position):
    return interfaceUtils.getBlock(position.x, position.y, position.z)


def area2d_to_worldposition(area_coord, set_blocktype=False):
    return WorldPosition(area[0] + area_coord[0],
                         height_at(area[0] + area_coord[0], area[1] + area_coord[1]),
                         area[1] + area_coord[1])


def get_surfacemap(world_slice):
    surface_map = []
    for x in range(area[2]):
        row = []
        for z in range(area[3]):
            row.append(area2d_to_worldposition((x, z)))
            row[-1].blocktype = world_slice.getBlockAt((row[-1].x, row[-1].y - 1, row[-1].z))
        surface_map.append(row)
    return surface_map


def indicate_build_area(build_area):
    pos1 = area2d_to_worldposition(build_area[0]) - WorldPosition(0, 1, 0)
    pos2 = area2d_to_worldposition((build_area[0][0] + build_area[1][0], build_area[0][1] + build_area[1][1])) - WorldPosition(0, 1, 0)

    volume = WorldVolume()
    volume.generate_box(pos1, pos2)
    print(volume)
    for block in volume:
        set_block(block, "oak_planks")


def select_house_dimensions(build_area):
    build_size = [0, 0]
    offset = [0, 0]
    # test = [3, 7]

    for i in range(2):
        if build_area[1][i] >= 9:
            max_size = build_area[1][i] - 2
        else:
            max_size = build_area[1][i]
            if build_area[1][i] % 2 == 0:
                max_size = build_area[1][i] - 1

        if int((max_size - 7)/2) > 0:
            variance = random.randrange(int((max_size - 7) / 2))
            variance = random.randrange(3) if variance > 2 else variance
        else:
            variance = 0

        build_size[i] = 8 + variance * 2
        offset[i] = int((build_area[1][i] - build_size[i])/2)

    offset_vector = WorldPosition(offset[0], 0, offset[1])
    pos1 = area2d_to_worldposition(build_area[0]) - WorldPosition(0, 1, 0) + offset_vector
    pos2 = pos1 + WorldPosition(build_size[0], 0, build_size[1])
    house_foundation_volume = WorldVolume()
    house_foundation_volume.generate_box(pos1, pos2)

    interfaceUtils.runCommand("say tp'ing to build location: " + str(pos1.x) + ", " + str(pos1.y) + ", " + str(pos1.z))
    interfaceUtils.runCommand("tp @a " + str(pos1.x) + " " + str(pos1.y + 10) + " " + str(pos1.z))

    return house_foundation_volume


if __name__ == '__main__':
    print(f"Build area is at position {area[0]}, {area[1]} with size {area[2]}, {area[3]}")

    # load the world data
    # this uses the /chunks endpoint in the background
    worldSlice = WorldSlice(area)

    # heightmap = mapUtils.calcGoodHeightmap(worldSlice)
    heightmap = worldSlice.heightmaps["MOTION_BLOCKING"]
    surfacemap = get_surfacemap(worldSlice)

    build_area = find_build_area(heightmap, surfacemap, area, 10, 0)
    # indicate_build_area(build_area)

    foundation_volume = select_house_dimensions(build_area)

    # fully generate all the details about house without actually placing the blocks
    house = House(foundation_volume, build_area)

    # replace what will be the inside of the house with air, only necessary in rough terrain
    for block in house.space_to_clear:
        set_block(block, block.blocktype)

    # place floor
    for block in house.floor:
        set_block(block, block.blocktype)

    # place the 4 walls, including door, windows, support pillars
    for wall in house.walls:
        for block in wall:
            set_block(block, block.blocktype)

    # place roof, including outer roof edge and the main area on top, also includes roof support and outside lanterns
    for block in house.roof:
        set_block(block, block.blocktype)

    # place cross beams inside house
    for block in house.inside_beams:
        set_block(block, block.blocktype)

    # place lanterns coming down from inside support beams
    for block in house.inside_lights:
        set_block(block, block.blocktype)

    # place unique furniture corners in all 4 corners of the house
    for corner in house.furniture_corners:
        for block in corner:
            set_block(block, block.blocktype)

    interfaceUtils.runCommand("say building complete :)")





















