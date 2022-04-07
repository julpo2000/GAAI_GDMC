# Modified by: Vincent Prins, s1935763

#! /usr/bin/python3
"""### Generate an example village.

The source code of this module contains examples for:
* Retrieving the build area
* Basic heightmap functionality
* Single block placement
* Batch block placement

It is not meant to be imported.
"""
__all__ = []
# __version__

import numpy as np
from house import House
import vectors as vec

import interfaceUtils
import mapUtils
from worldLoader import WorldSlice
from place_blocks import *
from random_generators import *


# x position, z position, x size, z size
area = (0, 0, 128, 128)  # default build area
heightmap = []

# see if a build area has been specified
# you can set a build area in minecraft using the /setbuildarea command
buildArea = interfaceUtils.requestBuildArea()
if buildArea != -1:
    x1 = buildArea["xFrom"]
    z1 = buildArea["zFrom"]
    x2 = buildArea["xTo"]
    z2 = buildArea["zTo"]
    area = (x1, z1, x2 - x1, z2 - z1)


def get_area_vectors(area):
    area_x_start = area[0]
    area_x_end = area[0] + area[2] - 1
    area_z_start = area[1]
    area_z_end = area[1] + area[3] - 1
    area_start = np.array([area_x_start, 0, area_z_start])
    area_end = np.array([area_x_end, 0, area_z_end])
    return area_start,area_end

def random_house_size():
    size_x = 100
    while(size_x > 20):
        size_x = 2 + np.random.randint(4,7) * np.random.randint(2,4)
    size_z = 100
    while(size_z > 20 or abs(size_x-size_z) < 4):
        size_z = 2 + np.random.randint(4,7) * np.random.randint(2,4)
    return size_x,size_z


def best_house_location(area_size, house_size):
    area_size_x = area_size[0]
    area_size_z = area_size[1]
    house_size_x = house_size[0]
    house_size_z = house_size[1]
    height_deviations = []

    for x in range(area_size_x - house_size_x + 1):
        height_deviations.append([])
        for z in range(area_size_z - house_size_z + 1):
            height_deviations[x].append(height_deviation([x,z], house_size))

    height_deviations = np.array(height_deviations)
    try:
        # Nonzero in order to avoid water
        min_i, min_j = np.where(height_deviations==np.min(height_deviations[np.nonzero(height_deviations)]))
        minimum = [min_i[0], min_j[0]]
        y_average = height_average(minimum, house_size)
        best_location = np.array([minimum[0], round(y_average), minimum[1]])
    except:
        best_location = None
    return best_location


def height_deviation(start, size):
    avg = height_average(start, size)
    if avg == 0: # Water
        return 0
    dev = 0.0
    for x in range(start[0], start[0] + size[0]):
        for z in range(start[1], start[1] + size[1]):
            dev += (float(heightmap[x,z]) - avg)**2
    return dev


def height_average(start, size):
    count = 0
    sum = 0
    for x in range(start[0], start[0] + size[0]):
        for z in range(start[1], start[1] + size[1]):
            if heightmap[x,z] == 0: # Water
                return 0
            sum += heightmap[x,z]
            count += 1
    avg = sum / count
    return avg


def build_house():
    global heightmap
    # load the world data
    # this uses the /chunks endpoint in the background
    worldSlice = WorldSlice(area)
    # calculate a heightmap suitable for building:
    heightmap = mapUtils.calcGoodHeightmap(worldSlice)
    area_start, area_end = get_area_vectors(area)


    best_location = None
    for i in range(30):
        size_x, size_z = random_house_size()
        area_size = [area[2], area[3]]
        house_size = [size_x + 4, size_z + 4]
        best_location = best_house_location(area_size, house_size)
        if best_location is not None:
            best_location += 2 * vec.XZ
            break
    
    if best_location is None:
        print("Could not find a suitable location for a house.")
        exit()


    platform_start = best_location + area_start + vec.UP
    House(platform_start, size_x, size_z)

    if USE_BATCHING:
        # we need to send any blocks remaining in the buffer
        interfaceUtils.sendBlocks()


if __name__ == '__main__':
    """Generate a village within the target area."""
    print(f"Build area is at position {area[0]}, {area[1]} with size {area[2]}x{area[3]}")
    n_houses = 1
    for i in range(n_houses):
        build_house()