from dataclasses import dataclass, field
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
from mc.static_block_lists import LAVA_BLOCKS, TREE_BLOCKS, TREE_LOGS, LEAVES
import matplotlib.pyplot as plt


def prepare_build_area(itf, world_data: WorldData, world: World=None):
    print("starting tree removal calculations..")
    remove_trees(itf, world_data, world)
    itf.sendBufferedBlocks()


def remove_surface_lava(itf, world_data):
    lava_blocks = []
    fire_blocks = []
    build_rect = world_data.build_rect

    for position in build_rect.inner:
        surface_height = world_data.heightmap[position.x - build_rect.offset.x, position.y - build_rect.offset.y]

        for height in range(surface_height - 20, surface_height + 20):
            block = world_data.world_slice.getBlockAt(position.x, height, position.y)
            if block in LAVA_BLOCKS:
                lava_blocks.append(ivec3(position.x, height, position.y))
            if block == 'minecraft:fire':
                fire_blocks.append(ivec3(position.x, height, position.y))

    placeList(itf, lava_blocks, Block('cobblestone'))
    placeList(itf, fire_blocks, Block('air'))
    itf.sendBufferedBlocks()


def remove_trees(itf, world_data, world, margin=3, tree_size=3):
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

    leaves_area = ndimage.binary_dilation(tree_remove_area * world_data.tree_map, iterations=6)
    possible_leaves = np.argwhere(leaves_area)

    for possible_leave in possible_leaves:
        height = world_data.heightmap[possible_leave[0], possible_leave[1]]
        position = ivec3(possible_leave[0], height, possible_leave[1])
        for y in range(40):
            if world_data.get_block_at(position + ivec3(0, y, 0)) in LEAVES:
                compound: TAG_Compound = world_data.get_compound_at(position + ivec3(0, y, 0))
                distance = compound["Properties"]["distance"].value

                possible_parents = get_neighbors_at_distance(position + ivec3(0, y, 0), int(distance))

                for possible_parent in possible_parents:
                    for tree in trees:
                        if possible_parent in tree.logs:
                            tree.leaves.append(position + ivec3(0, y, 0))

    print("removing trees..")
    transform = Transform(addY(world.build_rect.offset, y=0))
    itf.transform.push(transform)

    for tree in trees:
        placeList(itf, tree.leaves, Block("air"))
        placeList(itf, tree.logs, Block("air"))

    itf.transform.pop(transform)


def get_neighbors_at_distance(start: ivec3, distance: int):
    distance += 1
    neighbours = []

    for x in range(distance):
        for y in range(distance - x):
            for z in range(distance - x - y):
                neighbours.append(ivec3(x, y, z))

                neighbours.append(ivec3(-x, y, z))
                neighbours.append(ivec3(x, -y, z))
                neighbours.append(ivec3(x, y, -z))

                neighbours.append(ivec3(-x, -y, z))
                neighbours.append(ivec3(-x, y, -z))
                neighbours.append(ivec3(x, -y, -z))

                neighbours.append(ivec3(-x, -y, -z))

    neighbours = list(set(neighbours))

    for neighbour in neighbours:
        neighbour += start

    return neighbours


@dataclass
class Tree:
    position: ivec2
    logs: List[ivec3] = field(default_factory=list)
    leaves: List[ivec3] = field(default_factory=list)

