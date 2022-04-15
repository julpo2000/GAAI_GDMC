import copy
import matplotlib.pyplot as plt
from skimage import segmentation
import numpy as np
from interfaceUtils import runCommand

def find_build_area(heightmap, surfacemap, area, side_length, tolerance):
    resolution = 10

    potential_build_locations = find_intrest_maps(heightmap, surfacemap, area, resolution, tolerance, side_length**2)

    build_locations = []
    for map in potential_build_locations:
        build_locations.append(find_rectangle_in_map(map, side_length))

    biggest_area = None
    biggest_area_size = 0
    for location in build_locations:
        if location[1][0]*location[1][1] > biggest_area_size:
            biggest_area_size = location[1][0]*location[1][1]
            biggest_area = location

    if biggest_area is None:
        if tolerance == 2:
            raise ValueError("did not find area to build in")
        runCommand("say increasing tolerance for selecting build location")
        return find_build_area(heightmap, surfacemap, area, side_length, tolerance + 1)

    position, dimensions = biggest_area

    # potential_build_locations[0][position[0] - dimensions[0]:position[0], position[1]:position[1] + dimensions[1]] = 400
    # f, (ax1) = plt.subplots(1, 1)
    # ax1.imshow(potential_build_locations[0], origin='lower')
    # plt.show()

    return biggest_area


def find_intrest_maps(heightmap, surfacemap, area, resolution, tolerance, minimal_area):
    no_build_blocks = ["minecraft:water", "minecraft:ice"]
    no_water_heightmap = copy.deepcopy(heightmap)

    for x in range(len(no_water_heightmap)):
        for z in range(len(no_water_heightmap[0])):
            if surfacemap[x][z].blocktype in no_build_blocks:
                no_water_heightmap[x][z] = -200

    interest_maps = []
    for i in range(int(area[2]/resolution)):
        for k in range(int(area[3]/resolution)):
            if surfacemap[i*resolution][k*resolution].blocktype in no_build_blocks:
                continue

            interest_maps.append(segmentation.flood_fill(no_water_heightmap,
                                                         (i*resolution, k*resolution), 200, tolerance=tolerance))

    interest_maps_no_dupes = {array.tobytes(): array for array in interest_maps}
    interest_maps_no_dupes = interest_maps_no_dupes.values()

    potential_build_locations = []
    for map in interest_maps_no_dupes:
        if np.sum(np.count_nonzero(map == 200, axis=0)) > minimal_area:
            potential_build_locations.append(map)

    return potential_build_locations


def find_rectangle_in_map(map, length):
    vertical_coherence = np.zeros(map.shape)

    for i in range(map.shape[0]):
        for j in range(map.shape[1]):
            if map[i, j] == 200:
                for k in range(length*5):
                    if i + k >= map.shape[0]:   # out of bounds check
                        break
                    if map[i + k, j] == 200:
                        vertical_coherence[i, j] = k
                    else:
                        break

    rectangle_surfaces = np.zeros(map.shape)
    rectangle_dimensions = []

    for i in range(map.shape[0]):
        rectangle_dimensions.append([])
        for j in range(map.shape[1]):
            rectangle_dimensions[-1].append((0, 0))
            if vertical_coherence[i, j] > length:
                smallest_vertical_coherence = 999
                smallest_horizontal_coherence = 0
                for k in range(length*5):
                    rectangle_dimensions[i][j] = (smallest_vertical_coherence, smallest_horizontal_coherence)
                    if j + k >= map.shape[1]:   # out of bounds check
                        break
                    if vertical_coherence[i, j + k] > length:
                        smallest_vertical_coherence = min(int(smallest_vertical_coherence), int(vertical_coherence[i, j + k]))
                        smallest_horizontal_coherence = k
                        rectangle_surfaces[i, j] = int(smallest_horizontal_coherence * smallest_vertical_coherence)
                    else:
                        break

    biggest_square_index = np.unravel_index(rectangle_surfaces.argmax(), rectangle_surfaces.shape)
    biggest_square_dimensions = rectangle_dimensions[int(biggest_square_index[0])][int(biggest_square_index[1])]

    return biggest_square_index, biggest_square_dimensions  # , vertical_coherence

