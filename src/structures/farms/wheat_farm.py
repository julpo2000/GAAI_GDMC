import random
import numpy as np
from scipy import ndimage
from glm import ivec3, ivec2

from util.util import eprint

from gdpc.vector_tools import UP, XZ, Box
from gdpc.transform import Transform, rotatedBoxTransform
from mc.legacy_functions import rect_slice, set_rect_slice
from gdpc.block import Block
from gdpc.editor import Editor
from mc.static_block_lists import BANNNER_BLOCKS
from mc.worldData import WorldData

from agents.world import World
from agents.plot import Plot

import models


# ==================================================================================================
# Constants
# ==================================================================================================


EXPANSION_DISTANCE_FREE    = 2
EXPANSION_DISTANCE_FLAT    = 8    # Must be at least 2
INITIAL_SEED_RADIUS        = 4    # Must be at least 2
INITIAL_SEED_DENSITY       = 0.025
PREFERRED_SCARECROW_MARGIN = 3    # Preferred amount of blocks between the scarecrow and the edges.

HYDRATION_RANGE     = 4 # Range from water at which farmland blocks are hydrated. Don't change.
CROP_MAX_GROWTH_AGE = {"wheat": 7, "potatoes": 7, "beetroots": 3}

BITMASK_WATER     = 1
BITMASK_SCARECROW = 2


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_agriculture_farm(editor: Editor, world_data: WorldData, world: World, plot: Plot, farm_type: str = "wheat"):
    #placeRectOutline(editor, plot.rect, plot.height + 4, Block("blue_concrete"))
    farm_points_t = _expand_farm(plot, world_data, world)
    if farm_points_t is None:
        eprint("A farm failed to expand. This should be an extremely rare occurance.")
        return
    map_indices = tuple(np.transpose(farm_points_t[:,[0,2]]))
    world.farm_map.map[map_indices] = 1
    world.expanded_plot_map.map[map_indices] = 1
    _build_farm(editor, farm_points_t, world_data, world, farm_type)


def _expand_farm(plot: Plot, world_data: WorldData, world: World):
    """ Returns an array of [x, y, z, bitmask] rows, or None on failure """

    assert (
        plot.rect.size.x + 2*(EXPANSION_DISTANCE_FREE - INITIAL_SEED_RADIUS) >= 0 and
        plot.rect.size.y + 2*(EXPANSION_DISTANCE_FREE - INITIAL_SEED_RADIUS) >= 0
    ), "Plot is too small for a farm!"

    expansion_distance_total = EXPANSION_DISTANCE_FREE + EXPANSION_DISTANCE_FLAT

    max_rect = plot.rect.dilated(expansion_distance_total)
    farm_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)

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
    farm_map[tuple(np.transpose(initial_seeds_t))] = 1
    farm_map = ndimage.binary_dilation(farm_map, mask=allowed_map, iterations=INITIAL_SEED_RADIUS-1)
    farm_map = ndimage.binary_dilation(farm_map, mask=allowed_map, structure=np.ones((3,3))) # Smoothen

    # Get the heightmap slice for the max rect
    heightmap = np.pad(world_data.heightmap, pad_width=expansion_distance_total, mode="edge")
    heightmap = rect_slice(heightmap, max_rect.translated(ivec2(expansion_distance_total, expansion_distance_total)))

    # Expand over flat terrain
    unique_heights = np.unique(heightmap[np.nonzero(farm_map)])
    for height in unique_heights:
        mask = (heightmap == height) & allowed_map
        partial_farm_map = farm_map & mask
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, iterations=EXPANSION_DISTANCE_FLAT-1)
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, structure=np.ones((3,3))) # Smoothen
        farm_map |= partial_farm_map

    # Fill in tiny missed spots
    farm_map = ndimage.binary_closing(farm_map) & allowed_map

    # Select points to place water
    allowed_water_map = ndimage.binary_erosion(farm_map) # No water on the very edge!
    water_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)
    unique_heights = np.unique(heightmap[np.nonzero(farm_map)]) # We may have gained an additional height after the binary closing
    for height in unique_heights:
        mask = (heightmap == height)
        partial_water_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)
        hydrated_map      = np.ones ((max_rect.size.x, max_rect.size.y), dtype=int)
        hydrated_map[np.nonzero(farm_map & mask)] = 0 # Points not in the farm (at this height) are marked as hydrated
        while not np.all(hydrated_map):
            water_candidate_map = 1 - ndimage.binary_dilation(hydrated_map, structure=np.ones((3,3)), iterations=HYDRATION_RANGE)
            water_candidates_t  = np.argwhere(water_candidate_map)
            if water_candidates_t.shape[0] == 0: # We're gonna have some hydration overlap
                water_candidates_t = np.argwhere((1 - hydrated_map) & allowed_water_map)
            if water_candidates_t.shape[0] == 0: # We're gonna have even more hydration overlap (this happens if we cannot otherwise place water due to allowed_water_map)
                water_candidates_t = np.argwhere(ndimage.binary_dilation(1 - hydrated_map, structure=np.ones((3,3))) & allowed_water_map)
            if water_candidates_t.shape[0] == 0: # There's a thin bit of farm somewhere that we cannot hydrate while staying away from the edge
                break
            water_point = water_candidates_t[np.random.choice(np.arange(water_candidates_t.shape[0]))]
            partial_water_map[tuple(water_point)] = 1
            hydrated_map |= ndimage.binary_dilation(partial_water_map, structure=np.ones((3,3)), iterations=HYDRATION_RANGE)
        water_map |= partial_water_map
        farm_map  &= hydrated_map.astype(farm_map.dtype) # Remove farm points that we could not hydrate

    # Select a point to place a scarecrow
    scarecrow_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)
    preferred_scarecrow_mask = ndimage.binary_erosion(farm_map, iterations=PREFERRED_SCARECROW_MARGIN)
    scarecrow_candidates_t     = np.argwhere(preferred_scarecrow_mask & water_map) # Preference 1
    if scarecrow_candidates_t.shape[0] == 0:
        scarecrow_candidates_t = np.argwhere(preferred_scarecrow_mask & farm_map) # Preference 2
    if scarecrow_candidates_t.shape[0] == 0:
        scarecrow_candidates_t = np.argwhere(water_map) # Preference 3
    if scarecrow_candidates_t.shape[0] == 0:
        scarecrow_candidates_t = np.argwhere(farm_map) # Preference 4
    if scarecrow_candidates_t.shape[0] != 0: # There /really/ should be a spot in preference 4, but let's check just in case.
        scarecrow_point = scarecrow_candidates_t[np.random.choice(np.arange(scarecrow_candidates_t.shape[0]))]
        scarecrow_map[tuple(scarecrow_point)] = 1

    # Compute final bitmask map
    bitmask_map = BITMASK_WATER * water_map + BITMASK_SCARECROW * scarecrow_map

    # Return final [x, y, z, bitmask] rows
    points_2D_t = np.argwhere(farm_map)
    points_3D_t = np.insert(points_2D_t + np.array([max_rect.offset.x, max_rect.offset.y]), 1, heightmap[tuple(np.transpose(points_2D_t))] - 1, axis=1)
    final_rows  = np.insert(points_3D_t, 3, bitmask_map[tuple(np.transpose(points_2D_t))], axis=1)
    return final_rows


def _build_farm(editor: Editor, farm_points_t: np.ndarray, world_data: WorldData, world: World, farm_type: str):
    # Remove grass
    for np_point in farm_points_t:
        point = ivec3(np_point[0], np_point[1], np_point[2])
        editor.placeBlock(point + UP, Block("air"))
        editor.placeBlock(point + 2*UP, Block("air"))

    # Sort by height (ascending), so we place water-surrounding farmland from bottom to top
    farm_points_t = farm_points_t[farm_points_t[:,1].argsort()]

    # Place farm
    for np_point in farm_points_t:
        point        = ivec3(np_point[0], np_point[1], np_point[2])
        bitmask: int = np_point[3]

        if bitmask & BITMASK_WATER:
            _place_water_stack(editor, point, world_data, world, farm_type)
        else:
            _place_farm_stack(editor, point, farm_type)

        if bitmask & BITMASK_SCARECROW:
            _place_scarecrow(editor, point)


def _place_farm_stack(editor: Editor, point: ivec3, farm_type: str):
    max_age = CROP_MAX_GROWTH_AGE[farm_type]
    crop_blocks = [Block(farm_type, states={"age": str(max_age - i)}) for i in range(0, 3)]

    farmland = Block("farmland", states={"moisture": "7"})
    editor.placeBlock(point, farmland)
    editor.placeBlock(point + UP, crop_blocks)


def _place_water_stack(editor: Editor, point: ivec3, world_data: WorldData, world: World, farm_type: str):
    water = Block("minecraft:oak_slab", states={"type": "top", "waterlogged": "true"})

    editor.placeBlock(point + -1*UP, Block("dirt"))  # Just in case
    editor.placeBlock(point, water)

    # Surround with farm stacks to avoid spillage. We can safely extend one block, since it is
    # guaranteed that there is no water at the edge of the farm area.
    for dx in [-1, 0, 1]:
        for dz in [-1, 0, 1]:
            if dx == 0 and dz == 0: continue
            neighbor = point + ivec3(dx, 0, dz)
            if world_data.heightmap[neighbor.x, neighbor.z] - 1 >= point.y: continue
            editor.placeBlock(neighbor + -1*UP, Block("dirt"))
            _place_farm_stack(editor, neighbor, farm_type)
            world_data.heightmap[neighbor.x, neighbor.z] = neighbor.y + 1
            world.farm_map.map[neighbor.x, neighbor.z] = 1


def _place_scarecrow(editor: Editor, point: ivec3):
    rotation = np.random.choice([0,1,2,3])
    transform = rotatedBoxTransform(Box(point - XZ + UP, ivec3(3,0,3)), rotation)
    editor.transform.push(transform)

    models.scarecrow.build(editor)
    # This is not in the model since it needs to be placed last
    editor.placeBlock(ivec3(1,2,0), [Block(block_name, states={"facing": "north"}) for block_name in list(BANNNER_BLOCKS)])

    editor.transform.pop(transform)


def build_farm_borders(editor: Editor, world_data: WorldData, world: World):
    # Find the border points

    farm_edge_map: np.ndarray = world.farm_map.map - ndimage.binary_erosion(world.farm_map.map).astype(int)

    # I'm not fully sure if this natural border system is really an improvement. For walls it's kinda nice I think.
    natural_border_map = world.wall_map.map #| world_data.water_map
    forbidden_map      = ndimage.binary_dilation(natural_border_map).astype(int)
    allowed_map        = 1 - forbidden_map

    border_map  = farm_edge_map & allowed_map
    border_map |= (ndimage.binary_dilation(border_map).astype(int) & forbidden_map) # Fix gaps
    # border_map = ndimage.binary_opening(border_map, structure=np.ones(3,3)) # Remove tiny border segments

    # Place the border

    heights = world_data.heightmap[np.nonzero(border_map)]

    for np_point, height in zip(np.argwhere(border_map), heights):
        point = ivec3(np_point[0], height - 1, np_point[1])

        # Restore original surface block
        editor.placeBlock(point, Block(world_data.surface_blocks[point.x][point.z]))

        # Place border blocks
        # NOTE: stone might be better, but I do like wood as well.
        border_height = np.random.choice([1,2,3]) # Height in half-slabs
        if   border_height == 1:
            editor.placeBlock(point +   UP, Block("oak_slab"))
        elif border_height == 2:
            editor.placeBlock(point +   UP, Block("stripped_oak_log"))
            if random.uniform(0, 1) < 0.15:
                editor.placeBlock(point + 2*UP, Block("lantern"))
        elif border_height == 3:
            editor.placeBlock(point +   UP, Block("stripped_oak_log"))
            editor.placeBlock(point + 2*UP, Block("oak_slab"))
