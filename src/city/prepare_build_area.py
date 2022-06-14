from dataclasses import dataclass, field
from itertools import product
from typing import List

from glm import ivec2, ivec3
from nbt.nbt import TAG_Compound
from scipy import ndimage

from mc.geometry import placeList, placeRect, placeLine, placeCuboid
from mc.vectorUtil import Transform, addY, vecString, line_to_pixels, Area, Rect, dropY
from mc.interface import Interface, getBuildArea
from mc.worldData import WorldData
from agents.world import World
from util.range import Range
import numpy as np
from mc.block import Block
from mc.static_block_lists import LAVA_BLOCKS, TREE_BLOCKS, TREE_LOGS, LEAVES, RANDOM_SHIT_IN_TREES
from gdpc.lookup import VINES

from models import oak_tree1, spruce_tree1, birch_tree1, acacia_tree1
import matplotlib.pyplot as plt


def prepare_build_area(itf, world_data: WorldData, world: World):
    # surgical_precision_tree_removal(itf, world_data, world)
    bulldoze_and_replace_tree_removal(itf, world_data, world)
    itf.sendBufferedBlocks()


# TODO: This function takes a lot of time according to profiling. It is a prime candidate for optimization.
# jelmer note: thats cause it places a crap ton of blocks in forests
def bulldoze_and_replace_tree_removal(itf: Interface, world_data: WorldData, world: World, margin=5):
    transform = Transform(addY(world.build_rect.offset, y=0))
    itf.transform.push(transform)

    structures_map = world.plot_map.map + world.wall_map.map + world.road_map.map
    tree_remove_area1 = ndimage.binary_dilation(structures_map, iterations=margin)

    tree_remove_area2 = tree_remove_area1 * world_data.tree_map
    tree_remove_area2 = ndimage.binary_dilation(tree_remove_area2, iterations=12)

    print("removing trees..")
    for pos in np.argwhere(tree_remove_area2):
        height = world_data.heightmap[pos[0], pos[1]]

        position = ivec3(pos[0], height, pos[1])

        for y in range(40):
            block_name = world_data.get_block_at(position + ivec3(0, y, 0))
            if block_name in TREE_BLOCKS + VINES + RANDOM_SHIT_IN_TREES or (y > 1 and block_name == "minecraft:snow"):
                itf.placeBlock(position + ivec3(0, y, 0), Block("minecraft:air"))

    itf.sendBufferedBlocks()

    build_edge_guard = np.zeros_like(tree_remove_area2)
    build_edge_guard[4:-4, 4:-4] = 1
    trees_to_replant = (tree_remove_area2.astype(int) - tree_remove_area1.astype(int)) * world_data.tree_map * build_edge_guard
    print("replacing some trees..")
    replace_trees(itf, world_data, trees_to_replant)
    itf.sendBufferedBlocks()

    itf.transform.pop(transform)


def replace_trees(itf: Interface, world_data: WorldData, tree_locations):
    for tree in np.argwhere(tree_locations):
        model = oak_tree1
        height = world_data.heightmap[tree[0], tree[1]]
        block = world_data.get_block_at(ivec3(tree[0], height, tree[1]))
        if block == "minecraft:spruce_log":
            model = spruce_tree1
        if block == "minecraft:birch_log":
            model = birch_tree1
        if block == "minecraft:acacia_log":
            model = acacia_tree1
        transform = Transform(ivec3(tree[0] - model.size.x // 2, height, tree[1] - model.size.z // 2))
        itf.transform.push(transform)
        model.build(itf)
        itf.transform.pop(transform)



def surgical_precision_tree_removal(itf, world_data: WorldData, world: World):
    print("starting tree removal calculations..")
    trees = calculate_trees_to_remove(world_data, world)
    print("removing trees..")
    remove_trees(itf, world_data, world, trees)


def remove_surface_lava(itf, world_data):
    lava_blocks = []
    fire_blocks = []
    build_rect = world_data.build_rect

    for position in build_rect.inner:
        surface_height = world_data.heightmap[position.x - build_rect.offset.x, position.y - build_rect.offset.y]

        for height in range(surface_height - 5, surface_height + 5):
            block = world_data.world_slice.getBlockAt(position.x, height, position.y)
            if block in LAVA_BLOCKS:
                lava_blocks.append(ivec3(position.x, height, position.y))
            if block == 'minecraft:fire':
                fire_blocks.append(ivec3(position.x, height, position.y))

    placeList(itf, lava_blocks, Block('cobblestone'))
    placeList(itf, fire_blocks, Block('air'))
    itf.sendBufferedBlocks()
    itf.awaitBufferFlushes()


def calculate_trees_to_remove(world_data, world, margin=3):
    structures_map = world.plot_map.map + world.wall_map.map + world.road_map.map
    tree_remove_area = ndimage.binary_dilation(structures_map, iterations=margin)
    trees_to_remove = np.argwhere(tree_remove_area * world_data.tree_map)

    trees = []

    for tree in trees_to_remove:
        trees.append(Tree(position=tree))

    for tree in trees:
        height = world_data.heightmap[tree.position[0], tree.position[1]]
        position = ivec3(tree.position[0], height, tree.position[1])
        for y in range(40):
            if world_data.get_block_at(position + ivec3(0, y, 0)) in TREE_LOGS:
                tree.logs.append(position + ivec3(0, y, 0))

    leaves_area = ndimage.binary_dilation(tree_remove_area * world_data.tree_map, iterations=6) # 6 is the max distance from a log to a leaf
    leaves_area = np.clip(leaves_area - structures_map, 0, 1)

    possible_leaves = np.argwhere(leaves_area)

    for possible_leave in possible_leaves:
        height = world_data.heightmap[possible_leave[0], possible_leave[1]]
        position = ivec3(possible_leave[0], height, possible_leave[1])
        for y in range(40):
            found = False
            if world_data.get_block_at(position + ivec3(0, y, 0)) in LEAVES:
                compound: TAG_Compound = world_data.get_compound_at(position + ivec3(0, y, 0))
                distance = compound["Properties"]["distance"].value

                possible_parents = get_neighbors_at_distance(int(distance))

                for possible_parent in possible_parents:
                    if found:
                        break
                    for tree in trees:
                        if possible_parent + position + ivec3(0, y, 0) in tree.logs:
                            tree.leaves.append(position + ivec3(0, y, 0))
                            found = True
                            break

    return trees


def remove_trees(itf, world_data, world, trees):
    transform = Transform(addY(world.build_rect.offset, y=0))
    itf.transform.push(transform)

    # trees only include leaves at the edges of the structure map for performance reasons
    for tree in trees:
        placeList(itf, tree.leaves, Block("air"))
        placeList(itf, tree.logs, Block("air"))

    # remove leaves at the inside of build area
    structures_map = world.plot_map.map + world.wall_map.map + world.road_map.map
    positions = np.argwhere(structures_map)
    for pos in positions:
        height = world_data.heightmap[pos[0], pos[1]]
        list_of_positions = [ivec3(pos[0], height + y, pos[1]) for y in range(60)]
        blocks_to_remove = world_data.check_blocks_for_type(list_of_positions, TREE_BLOCKS)
        placeList(itf, blocks_to_remove, Block("air"))

    itf.transform.pop(transform)


def get_neighbors_at_distance(distance: int):
    x = list(range(distance + 1))

    all_permutation = product(x, repeat=3)
    result = []
    for permutation in all_permutation:
        if sum(permutation) == distance:
            x1 = permutation[0]
            y1 = permutation[1]
            z1 = permutation[2]

            result.append(ivec3(x1, y1, z1))

            result.append(ivec3(-x1, y1, z1))
            result.append(ivec3(x1, -y1, z1))
            result.append(ivec3(x1, y1, -z1))

            result.append(ivec3(-x1, -y1, z1))
            result.append(ivec3(x1, -y1, -z1))
            result.append(ivec3(-x1, y1, -z1))

            result.append(ivec3(-x1, -y1, -z1))

    return list(set(result))


@dataclass
class Tree:
    position: ivec2
    logs: List[ivec3] = field(default_factory=list)
    leaves: List[ivec3] = field(default_factory=list)
