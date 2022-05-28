
import numpy as np
from scipy import ndimage
from glm import ivec3

from mc.vectorUtil import UP, Transform, rect_slice, set_rect_slice
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeRectOutline
from mc.worldData import WorldData

from agents.world import World
from agents.plot import Plot


# ==================================================================================================
# Constants
# ==================================================================================================


EXPANSION_DISTANCE_FREE = 2
EXPANSION_DISTANCE_FLAT = 4    # Must be at least 2
INITIAL_SEED_RADIUS     = 4    # Must be at least 2
INITIAL_SEED_DENSITY    = 0.02

HYDRATION_RANGE         = 4 # Range from water at which farmland blocks are hydrated. Don't change.


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_wheat_farm(itf: Interface, world_data: WorldData, world: World, plot: Plot):
    placeRectOutline(itf, plot.rect, plot.height + 4, Block("blue_concrete"))
    farm_points_t = _expand_farm(plot, world_data, world)
    if farm_points_t is not None:
        _build_farm(itf, farm_points_t, world_data)


def _expand_farm(plot: Plot, world_data: WorldData, world: World):
    """ Returns an array of [x, y, z, add_water_here] rows, or None on failure """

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
    forbidden_map = world_data.water_map | world_data.structure_map | other_plot_map | world.road_map.map | world.wall_map.map
    forbidden_map = np.pad(forbidden_map, pad_width=expansion_distance_total, constant_values=1) # Forbid points outside the build area
    forbidden_map = rect_slice(forbidden_map, max_rect.translated(expansion_distance_total))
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
    heightmap = rect_slice(heightmap, max_rect.translated(expansion_distance_total))
    unique_heights = np.unique(heightmap[np.nonzero(farm_map)])

    # Expand over flat terrain
    for water_height in unique_heights:
        mask = (heightmap == water_height) & allowed_map
        partial_farm_map = farm_map & mask
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, iterations=EXPANSION_DISTANCE_FLAT-1)
        partial_farm_map = ndimage.binary_dilation(partial_farm_map, mask=mask, structure=np.ones((3,3))) # Smoothen
        farm_map |= partial_farm_map

    # Select points to place water
    allowed_water_map = ndimage.binary_erosion(farm_map) # No water on the very edge!
    water_map = np.zeros((max_rect.size.x, max_rect.size.y), dtype=int)
    for water_height in unique_heights:
        mask = (heightmap == water_height)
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
            if water_candidates_t.shape[0] == 0: # I'm 95% sure this is impossible, but let's check just in case.
                return None
            water_point = water_candidates_t[np.random.choice(np.arange(water_candidates_t.shape[0]))]
            partial_water_map[tuple(water_point)] = 1
            hydrated_map |= ndimage.binary_dilation(partial_water_map, structure=np.ones((3,3)), iterations=HYDRATION_RANGE)
        water_map |= partial_water_map

    # Return final [x, y, z, add_water_here] rows
    points_2D_t = np.argwhere(farm_map)
    points_3D_t = np.insert(points_2D_t + np.array([max_rect.offset.x, max_rect.offset.y]), 1, heightmap[tuple(np.transpose(points_2D_t))] - 1, axis=1)
    final_rows  = np.insert(points_3D_t, 3, water_map[tuple(np.transpose(points_2D_t))], axis=1)
    return final_rows


def _build_farm(itf: Interface, farm_points_t: np.ndarray, world_data: WorldData):
    # Sort by height (ascending), so we place water-surrounding farmland from bottom to top
    farm_points_t = farm_points_t[farm_points_t[:,1].argsort()]

    for np_point in farm_points_t:
        point          = ivec3(np_point[0], np_point[1], np_point[2])
        is_water: bool = (np_point[3] == 1)

        if is_water:
            _place_water_stack(itf, point, world_data)
        else:
            _place_farm_stack(itf, point)


def _place_farm_stack(itf: Interface, point: ivec3):
    wheat = Block(["wheat[age=7]", "wheat[age=6]", "wheat[age=5]"])
    farmland = Block("farmland", otherData="moisture=7")

    itf.placeBlock(Transform(point        ), farmland     )
    itf.placeBlock(Transform(point +    UP), wheat        )
    itf.placeBlock(Transform(point +  2*UP), Block("air") )


def _place_water_stack(itf: Interface, point: ivec3, world_data: WorldData):
    water = Block("minecraft:oak_slab", otherData="type=top, waterlogged=true")

    itf.placeBlock(Transform(point + -1*UP), Block("dirt")) # Just in case
    itf.placeBlock(Transform(point        ), water        )
    itf.placeBlock(Transform(point +    UP), Block("air") )
    itf.placeBlock(Transform(point +  2*UP), Block("air") )

    # Surround with farm stacks to avoid spillage. We can safely extend one block, since it is
    # guaranteed that there is no water at the edge of the farm area.
    for dx in [-1, 0, 1]:
        for dz in [-1, 0, 1]:
            if dx == 0 and dz == 0: continue
            if world_data.heightmap[point.x + dx, point.z + dz] - 1 >= point.y: continue
            _place_farm_stack(itf, point + ivec3(dx, 0, dz))
