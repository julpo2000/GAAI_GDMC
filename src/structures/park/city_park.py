import numpy as np
from scipy import ndimage

from glm import ivec3, ivec2
from gdpc.lookup import SMALL_FLOWERS, TALL_FLOWERS, GRASSES

from util.util import eprint

from gdpc.vector_tools import UP, XZ, Box
from gdpc.transform import Transform, rotatedBoxTransform
from mc.legacy_functions import rect_slice, set_rect_slice
from gdpc.block import Block
from gdpc.editor import Editor
from mc.worldData import WorldData

from agents.world import World
from agents.plot import Plot

import models


# ==================================================================================================
# Constants
# ==================================================================================================


EXPANSION_DISTANCE_FREE    = 6
EXPANSION_DISTANCE_FLAT    = 7    # Must be at least 2
INITIAL_SEED_RADIUS        = 4    # Must be at least 2
INITIAL_SEED_DENSITY       = 0.025
PREFERRED_LANTERN_MARGIN   = 4    # Preferred amount of blocks between the lantern and the edges.

BITMASK_LANTERN = 1


# ==================================================================================================
# Implementation
# ==================================================================================================


# Most of this code is duplicated from wheat_farm.py. In case you ever feel like fixing the
# duplication, wheat_farm.py is the canonical version.


def build_city_park(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    park_points_t = _expand_park(plot, world_data, world)
    if park_points_t is None:
        eprint("A city park failed to expand. This should be an extremely rare occurance.")
        return
    world.expanded_plot_map.map[tuple(np.transpose(park_points_t[:,[0,2]]))] = 1
    _build_park(editor, park_points_t)


def _expand_park(plot: Plot, world_data: WorldData, world: World):
    """ Returns an array of [x, y, z, bitmask] rows, or None on failure """

    assert (
        plot.rect.size.x + 2*(EXPANSION_DISTANCE_FREE - INITIAL_SEED_RADIUS) >= 0 and
        plot.rect.size.y + 2*(EXPANSION_DISTANCE_FREE - INITIAL_SEED_RADIUS) >= 0
    ), "Plot is too small for a city park!"

    expansion_distance_total = EXPANSION_DISTANCE_FREE + EXPANSION_DISTANCE_FLAT

    max_rect = plot.rect.dilated(expansion_distance_total)
    park_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)

    # Determine forbidden points
    other_plot_map = np.copy(world.plot_map.map)
    set_rect_slice(other_plot_map, plot.rect, 0) # Don't forbid our own plot
    forbidden_map = world_data.water_map | world_data.structure_map | other_plot_map | world.expanded_plot_map.map | world.road_map.map | world.wall_map.map
    forbidden_map = np.pad(forbidden_map, pad_width=expansion_distance_total, constant_values=1) # Forbid points outside the build area
    forbidden_map = rect_slice(forbidden_map, max_rect.translated(ivec2(expansion_distance_total, expansion_distance_total)))
    allowed_map = 1 - forbidden_map

    # Set initial seeds and expand freely
    candidates_t = np.array([[point.x, point.y] for point in plot.rect.dilated(EXPANSION_DISTANCE_FREE - INITIAL_SEED_RADIUS).inner]) - np.array([max_rect.offset.x, max_rect.offset.y])
    candidates_t = candidates_t[np.nonzero(allowed_map[tuple(np.transpose(candidates_t))])]
    if candidates_t.shape[0] == 0: # Pretty sure this is impossible after the assert, but the check doesn't hurt.
        return None
    initial_seeds_t = candidates_t[np.random.choice(
        np.arange(candidates_t.shape[0]),
        size=int(np.ceil(INITIAL_SEED_DENSITY*candidates_t.shape[0])),
        replace=False
    )]
    park_map[tuple(np.transpose(initial_seeds_t))] = 1
    park_map = ndimage.binary_dilation(park_map, mask=allowed_map, iterations=INITIAL_SEED_RADIUS-1)
    park_map = ndimage.binary_dilation(park_map, mask=allowed_map, structure=np.ones((3,3))) # Smoothen

    # Get the heightmap slice for the max rect
    heightmap = np.pad(world_data.heightmap, pad_width=expansion_distance_total, mode="edge")
    heightmap = rect_slice(heightmap, max_rect.translated(ivec2(expansion_distance_total, expansion_distance_total)))

    # Expand over flat terrain
    unique_heights = np.unique(heightmap[np.nonzero(park_map)])
    for height in unique_heights:
        mask = (heightmap == height) & allowed_map
        partial_farm_map = park_map & mask
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, iterations=EXPANSION_DISTANCE_FLAT-1)
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, structure=np.ones((3,3))) # Smoothen
        park_map |= partial_farm_map

    # Fill in tiny missed spots
    park_map = ndimage.binary_closing(park_map) & allowed_map

    # Select a point to place a lantern
    lantern_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)
    preferred_lantern_mask = ndimage.binary_erosion(park_map, iterations=PREFERRED_LANTERN_MARGIN)
    lantern_candidates_t     = np.argwhere(preferred_lantern_mask) # Preference 1
    if lantern_candidates_t.shape[0] == 0:
        lantern_candidates_t = np.argwhere(preferred_lantern_mask & park_map) # Preference 2
    if lantern_candidates_t.shape[0] == 0:
        lantern_candidates_t = np.argwhere(park_map) # Preference 3
    if lantern_candidates_t.shape[0] != 0: # There /really/ should be a spot in preference 3, but let's check just in case.
        lantern_point = lantern_candidates_t[np.random.choice(np.arange(lantern_candidates_t.shape[0]))]
        lantern_map[tuple(lantern_point)] = 1

    # Compute final bitmask map
    bitmask_map = BITMASK_LANTERN * lantern_map

    # Return final [x, y, z, bitmask] rows
    points_2D_t = np.argwhere(park_map)
    points_3D_t = np.insert(points_2D_t + np.array([max_rect.offset.x, max_rect.offset.y]), 1, heightmap[tuple(np.transpose(points_2D_t))] - 1, axis=1)
    final_rows  = np.insert(points_3D_t, 3, bitmask_map[tuple(np.transpose(points_2D_t))], axis=1)
    return final_rows


def _build_park(editor: Editor, farm_points_t: np.ndarray):
    # Remove grass
    for np_point in farm_points_t:
        point = ivec3(np_point[0], np_point[1], np_point[2])
        editor.placeBlock(point + UP, Block("air"))
        editor.placeBlock(point + 2*UP, Block("air"))

    # Sort by height (ascending), so we place water-surrounding farmland from bottom to top
    farm_points_t = farm_points_t[farm_points_t[:,1].argsort()]

    # Place park
    for np_point in farm_points_t:
        point        = ivec3(np_point[0], np_point[1], np_point[2])
        bitmask: int = np_point[3]

        if bitmask & BITMASK_LANTERN:
            _place_lantern(editor, point)
            continue

        _place_park_stack(editor, point)


def _place_park_stack(editor: Editor, point: ivec3):
    flowers = list(SMALL_FLOWERS | TALL_FLOWERS | GRASSES)
    flowers.remove("minecraft:wither_rose")
    flowers += [None] * 40
    flower_blocks = [Block(block_name) for block_name in flowers]
    editor.placeBlock(point + -1*UP, Block("dirt"))
    editor.placeBlock(point, Block("grass_block"))
    editor.placeBlock(point + UP, flower_blocks)


def _place_lantern(editor: Editor, point: ivec3):
    rotation = np.random.choice([0,1,2,3])
    transform = rotatedBoxTransform(Box(point - XZ + UP, ivec3(3,0,3)), rotation)
    editor.transform.push(transform)
    models.park_lantern.build(editor)
    editor.transform.pop(transform)
