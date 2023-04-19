import copy
import math
import random
from typing import Any, List, Optional, Union

from gdpc.vector_tools import Box, Rect, SOUTH, EAST, WEST, NORTH
from gdpc.block import Block
from gdpc.transform import Transform
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from glm import ivec3, ivec2, bvec3
import numpy as np
from scipy import ndimage
from util.range import Range


DIRECTIONS_AROUND_IN_PLANE = [EAST, WEST, SOUTH, NORTH]

def mix_blocks_into_palette(*args) -> List[Block]:
    block_list = []

    for i in range(1, len(args) + 1, 2):
        for _ in range(args[i]):
            block_list.append(args[i - 1])

    return [Block(block_name) for block_name in block_list]


def areaBetween(cornerA: ivec3, cornerB: ivec3):
    """ Returns the Box between [cornerA] and [cornerB], which may be any opposing corners """
    first = ivec3(
        cornerA.x if cornerA.x <= cornerB.x else cornerB.x,
        cornerA.y if cornerA.y <= cornerB.y else cornerB.y,
        cornerA.z if cornerA.z <= cornerB.z else cornerB.z,
    )
    last = ivec3(
        cornerA.x if cornerA.x > cornerB.x else cornerB.x,
        cornerA.y if cornerA.y > cornerB.y else cornerB.y,
        cornerA.z if cornerA.z > cornerB.z else cornerB.z,
    )
    return Box(first, last - first + 1)


def sum_of_rect(rect: Rect, array):
    return np.sum(rect_slice(array, rect))


def rect_slice(array: np.ndarray, rect: Rect):
    return array[rect.begin.x:rect.end.x, rect.begin.y:rect.end.y]


def find_rectangles_in_array(array: np.ndarray, exact_size: ivec2):
    """ Expects array of 0's and 1's. Returns list of Rects for which the array contain all 1's """
    kernel = np.ones(exact_size)
    offset = [math.ceil(exact_size.x / 2) - 1, math.ceil(exact_size.y / 2) - 1]
    output = ndimage.convolve(array, kernel, mode="constant", cval=0, origin=offset)
    rect_locations = np.where(output == exact_size.x * exact_size.y)

    listed_locations = list(zip(rect_locations[0], rect_locations[1]))
    if len(listed_locations) > 5000:
        listed_locations = random.sample(listed_locations, 5000)

    rect_offsets = [ivec2(coord[0], coord[1]) for coord in listed_locations]
    return [Rect(offset=offset, size=exact_size) for offset in rect_offsets]


def set_rect_slice(array: np.ndarray, rect: Rect, value: Any):
    array[rect.begin.x:rect.end.x, rect.begin.y:rect.end.y] = value


def set_rect(array: np.ndarray, rect: Rect, value: int = 1):
    array[rect.offset.x:rect.offset.x + rect.size.x, rect.offset.y:rect.offset.y + rect.size.y] = value


def direction_to_rotation(direction: ivec2):
    """ Returns the rotation that rotates (0,-1) closest to [direction]"""
    vec = to_axis_vector(direction)
    if vec.y < 0: return 0
    if vec.x > 0: return 1
    if vec.y > 0: return 2
    if vec.x < 0: return 3
    raise ValueError()


def to_axis_vector(vec: ivec2):
    if abs(vec.x) > abs(vec.y):
        if vec.x < 0:
            return ivec2(-1, 0)
        else:
            return ivec2(1, 0)
    else:
        if vec.y < 0:
            return ivec2(0, -1)
        else:
            return ivec2(0, 1)


def find_point_closest_to_rect(rect: Rect, point_array: np.ndarray):
    """ Returns the point from [point_array] closest to [rect] and the point of [rect] it is
        closest to, according to the L1 distance """
    assert point_array.shape[1] == 2, "point_array should be a list of 2-dimensional points"
    # This can surely be simplified
    d1 = np.array([rect.begin.x, rect.begin.y]) - point_array
    d2 = point_array - np.array([rect.end.x - 1, rect.end.y - 1])
    d = np.maximum(0, np.maximum(d1, d2))
    distances = np.sum(d, axis=1)
    index = np.argmin(distances)
    closest_road_point = point_array[index]
    side_sign = 2 * (closest_road_point >= [rect.end.x, rect.end.y]) - 1
    rect_point = closest_road_point - side_sign * d[index]
    return ivec2(closest_road_point[0], closest_road_point[1]), ivec2(rect_point[0], rect_point[1])


def is_rect_horizontal_to_points(rect: Rect, point_array: np.ndarray):
    """ Returns whether [rect] is oriented horizontally with respect to the point from [point_array]
        that is closest to it. Always returns True for square rects. """
    if rect.size.x == rect.size.y: return True
    closest_point, rect_point = find_point_closest_to_rect(rect, point_array)
    direction = to_axis_vector(closest_point - rect_point)
    return bool(direction[0]) ^ bool(rect.size.x > rect.size.y)


def is_rect_vertical_to_points(rect: Rect, point_array: np.ndarray):
    """ Returns whether [rect] is oriented vertically with respect to the point from [point_array]
        that is closest to it. Always returns True for square rects. """
    if rect.size.x == rect.size.y: return True
    return not is_rect_horizontal_to_points(rect, point_array)

def rectBetween(cornerA: ivec2, cornerB: ivec2):
    """ Returns the Rect between [cornerA] and [cornerB], which may be any opposing corners """
    first = ivec2(
        cornerA.x if cornerA.x <= cornerB.x else cornerB.x,
        cornerA.y if cornerA.y <= cornerB.y else cornerB.y,
    )
    last = ivec2(
        cornerA.x if cornerA.x > cornerB.x else cornerB.x,
        cornerA.y if cornerA.y > cornerB.y else cornerB.y,
    )
    return Rect(first, last - first + 1)

def line_to_voxels(line: Range[ivec3], width: int = 1) -> List[ivec3]:
    voxel_array = line_to_voxels_numpy(line, width)
    return [ivec3(pixel[0], pixel[1], pixel[2]) for pixel in voxel_array]

def line_to_voxels_numpy(line: Range[ivec3], width: int = 1):
    delta = np.array(line.max - line.min)
    max_delta = int(max(abs(delta)))
    if max_delta == 0:
        return np.array([])
    voxels = delta[np.newaxis,:] * np.arange(max_delta + 1)[:,np.newaxis] / max_delta + np.array(line.min)
    voxels = np.rint(voxels).astype(np.signedinteger)

    if width > 1:
        min_voxel = np.array([min(line.max.x, line.min.x), min(line.max.y, line.min.y), min(line.max.z, line.min.z)])

        # convert pixel list to np array
        array_width = max_delta + width*2
        array = np.zeros((array_width, array_width, array_width), dtype=int)
        array[tuple(np.transpose(voxels - min_voxel + width))] = 1

        # dilate pixel array (make it THICC)
        if width > 1:
            array = ndimage.binary_dilation(array, iterations = width - 1)

        # rebuild pixel list from array
        voxels = np.argwhere(array) + min_voxel - width

    return voxels

def line_to_pixels(line: Range[ivec2], width: int = 1):
    pixel_array = line_to_pixels_numpy(line, width)
    return [ivec2(pixel[0], pixel[1]) for pixel in pixel_array]

def line_to_pixels_numpy(line: Range[ivec2], width: int = 1):
    delta = np.array(line.max - line.min)
    max_delta = int(max(abs(delta)))
    if max_delta == 0:
        return np.array([])
    pixels = delta[np.newaxis,:] * np.arange(max_delta + 1)[:,np.newaxis] / max_delta + np.array(line.min)
    pixels = np.rint(pixels).astype(np.signedinteger)

    if width > 1:
        min_pixel = np.array([min(line.max.x, line.min.x), min(line.max.y, line.min.y)])

        # convert pixel list to np array
        array = np.zeros((max_delta + width*2, max_delta + width*2), dtype=int)
        array[tuple(np.transpose(pixels - min_pixel + width))] = 1

        # dilate pixel array (make it THICC)
        if width > 1:
            array = ndimage.binary_dilation(array, iterations = width - 1)

        # rebuild pixel list from array
        pixels = np.argwhere(array) + min_pixel - width

    return pixels

def vecString(vec: Union[ivec2, ivec3]):
    """ The default __str__ is not very nice to read """
    if isinstance(vec, ivec2):
        return f"({vec.x}, {vec.y})"
    if isinstance(vec, ivec3):
        return f"({vec.x}, {vec.y}, {vec.z})"
    return ""

def flipXBoxTransform(area: Box):
    return Transform(
        translation = ivec3((area.size.x-1),0,0),
        flip = bvec3(True,False,False)
    )

def flipZBoxTransform(area: Box):
    return Transform(
        translation = ivec3(0,0,(area.size.z-1)),
        flip = bvec3(False,False,True)
    )

# the order is important for the cellulair houses
def get_ivec2_neighbors(point: ivec2):
    return [ivec2(point.x - 1, point.y), ivec2(point.x, point.y - 1),
            ivec2(point.x + 1, point.y), ivec2(point.x, point.y + 1)]

# old geometry funcs:
def placeList(editor: Editor, block_list: List[ivec3], block: Union[Block, List[Block]], rotation: int = 0,
              replace: Optional[Union[str, List[str]]] = None):
    for block_pos in block_list:
        with editor.pushTransform(Transform(rotation=rotation)):
            editor.placeBlock(block_pos, block, replace)


def placeCornerPillars(editor, area, block):
    pillar = Box(area.begin, ivec3(1,area.size.y,1))
    placeBox(editor, pillar, block)
    pillar.begin += EAST * (area.size.x-1)
    placeBox(editor, pillar, block)
    pillar.begin += SOUTH * (area.size.z-1)
    placeBox(editor, pillar, block)
    pillar.begin -= EAST * (area.size.x-1)
    placeBox(editor, pillar, block)


def grey_dilation_with_float_footprint(input: np.array, footprint: np.array, iterations=1) -> np.array:
    footprint = np.asarray(footprint)
    input = np.asarray(input)
    if len(input.shape) != len(footprint.shape):
        raise ValueError("input and footprint must have same amount of dimensions")

    offset = tuple([x // 2 for x in footprint.shape])
    output = copy.deepcopy(input)

    for _ in range(iterations):
        non_zeros = np.argwhere(output)
        temp = copy.deepcopy(output)

        for non_zero in non_zeros:
            new_values = output[tuple(non_zero)] * footprint
            for arg in np.argwhere(new_values):
                index = tuple(non_zero - offset + arg)

                # out-of-bounds checking
                if any(np.array(index) < 0) or any(np.array(index) >= output.shape):
                    continue
                temp[index] = max(new_values[tuple(arg)], output[index])
                # temp[index] += new_values[tuple(arg)]
        output = temp
    return output


