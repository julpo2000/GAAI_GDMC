import math
import random
from typing import List
import numpy as np
from glm import ivec3

from agents.world import World
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.vector_tools import length, DOWN, addY
from mc.legacy_functions import line_to_voxels, grey_dilation_with_float_footprint, placeList
from mc.worldData import WorldData
from agents.plot import Plot
from structures.cellulair_structure.cell_house_rewrite.cardinal_util import get_vectors_in_circle
from structures.trees.procedural_trees.tree_settings import TreeSettings, BranchSettings, get_branch_settings
from util.polar_coords import SphereCoords
from util.range import Range


class Branch:
    def __init__(self, start_point: ivec3, size: int, settings: BranchSettings, parent = None, width: int = 1, polar_angle: float = 0,
                 azimuthal_angle: float = 0):
        self.size = size
        self.width = width
        self.parent = parent
        self.polar_angle = polar_angle
        self.azimuthal_angle = azimuthal_angle
        self.settings = settings

        self.start_point = start_point
        self.end_point = start_point + ivec3(SphereCoords(size, self.polar_angle, self.azimuthal_angle).to_cartesian())

        polar_bendiness = settings.polar_bendiness * random.random()
        azimuthal_bendiness = settings.azimuthal_bendiness * (random.random() * 2 - 1)
        self.mid_point = start_point + ivec3(SphereCoords(size * 0.5, self.polar_angle + polar_bendiness,
                                                          self.azimuthal_angle + azimuthal_bendiness).to_cartesian())

        self.thicc_point = start_point + ivec3(SphereCoords(size * 0.2, self.polar_angle + polar_bendiness, self.azimuthal_angle + azimuthal_bendiness).to_cartesian())
        self.root_point = start_point + ivec3(SphereCoords(size * 0.1, self.polar_angle + polar_bendiness, self.azimuthal_angle + azimuthal_bendiness).to_cartesian())

        self.main_voxels = line_to_voxels(Range(self.start_point, self.mid_point), width=1)
        self.main_voxels += line_to_voxels(Range(self.mid_point, self.end_point), width=1)

        self.branch_voxels = []

        # single width line from base to midpoint and midpoint to end
        self.branch_voxels += line_to_voxels(Range(self.start_point, self.mid_point), width=1)
        self.branch_voxels += line_to_voxels(Range(self.mid_point, self.end_point), width=1)

        for i in range(self.width):
            # main branch, start at width and taper towards end
            for direction in get_vectors_in_circle(i):
                self.branch_voxels += line_to_voxels(Range(self.start_point + direction, self.mid_point + (direction // 2)), width=1)
                self.branch_voxels += line_to_voxels(Range(self.mid_point + (direction // 2), self.end_point), width=1)

            # no parent means it's not the trunk
            if parent:
                continue

            for direction in get_vectors_in_circle(i):
                # straight down from trunk into the ground
                self.branch_voxels += line_to_voxels(Range(self.start_point + direction,
                                                           self.start_point + direction + DOWN * 7), width=1)

                # add thicker bottom to trunk
                if random.random() < settings.root_intensity:
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction, self.thicc_point),
                                                         width=1)
                    # underground part of roots
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction + DOWN*5, self.start_point + direction),
                                                         width=1)
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction*2 + DOWN*8, self.start_point + direction + DOWN*5),
                                                         width=1)

            # add wide roots to trunk
            for direction in get_vectors_in_circle(i + 3):
                if random.random() < settings.root_intensity:
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction, self.root_point),
                                                         width=1)

                    # underground part of wide roots
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction + DOWN*2, self.start_point + direction),
                                                         width=1)
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction*2 + DOWN*5, self.start_point + direction + DOWN*2),
                                                         width=1)
                    self.branch_voxels += line_to_voxels(Range(self.start_point + direction*2 + DOWN*9, self.start_point + direction*2 + DOWN*5),
                                                         width=1)

        self.child_branches = []


class ProceduralTree:
    def __init__(self, world: World, world_data: WorldData, plot: Plot, settings: TreeSettings):
        self.plot = plot
        self.leaf_probabilities = np.zeros((plot.rect.size.x, 150, plot.rect.size.y))
        self.plot_middle = addY(plot.rect.middle - plot.rect.offset, 0)

        self.settings = settings
        random.seed(settings.random_seed)

        self.trunk = Branch(self.plot_middle, settings=get_branch_settings(self.settings.size, self.settings.branch_settings),
                            size=settings.size, polar_angle=settings.trunk_polar_angle * random.random(),
                            azimuthal_angle=settings.trunk_azimuthal_angle * random.random(), width=settings.width)

        self.branches_by_generations = [[self.trunk]]
        self.all_branches = [self.trunk]

        # generate branches
        for i in range(settings.branch_generations):
            all_new_branches = []
            for branch in self.branches_by_generations[-1]:
                if branch.width > 1 or branch.parent is None or branch.parent.width > 1:
                    all_new_branches += self.make_branches(branch,
                                                           get_branch_settings(branch.size, settings.branch_settings))

            self.branches_by_generations.append(all_new_branches)

        # generate leaf probabilities
        for branch in self.all_branches:
            self.make_leaves(branch, start_from=branch.width + settings.leaf_ball_start_loc,
                             size=branch.width + settings.leaf_ball_size, density=settings.leaf_density)

        # generate final leaf locations
        possible_leaves = np.argwhere(self.leaf_probabilities)
        self.leaves = []
        for possible_leaf in possible_leaves:
            if self.leaf_probabilities[tuple(possible_leaf)] > random.random():
                self.leaves.append(ivec3(possible_leaf[0], possible_leaf[1], possible_leaf[2]))

    def make_branches(self, parent_branch: Branch, settings: BranchSettings) -> List[Branch]:
        previous_around_angle = 0
        new_branches = []
        # spawn child branches
        for k, parent_branch_block in enumerate(parent_branch.main_voxels):
            for _ in range(parent_branch.width):
                if k < settings.branches_start_at:
                    continue
                if len(parent_branch.child_branches) >= settings.max_nr_branches:
                    break
                if random.random() > self.settings.branch_density:
                    continue
                azimuthal_angle = (random.uniform(settings.previous_angle_margin,
                                               math.tau - settings.previous_angle_margin)
                                + previous_around_angle) % math.tau
                previous_around_angle = azimuthal_angle
                polar_angle = random.uniform(settings.min_polar_angle, settings.max_polar_angle)

                size_height_multiplier = 1 - (k - settings.branches_start_at) / (
                            len(parent_branch.main_voxels) - settings.branches_start_at)
                branch_size = int(random.randrange(settings.min_branch_length, settings.max_branch_length + 1)
                                                               * size_height_multiplier)

                branch_end_point = parent_branch_block + ivec3(
                    SphereCoords(branch_size, polar_angle, azimuthal_angle).to_cartesian())

                # attempt to spawn branch, end point is required to be some blocks away from another branch
                tries = 0
                while any(
                        [length((branch_end_point - existing_branch.end_point)) < settings.min_distance_between_branches
                         for existing_branch in self.all_branches]):
                    azimuthal_angle = (azimuthal_angle + 0.2 * math.pi) % math.pi
                    branch_end_point = parent_branch_block + ivec3(
                        SphereCoords(branch_size, polar_angle, azimuthal_angle).to_cartesian())

                    tries += 1
                    if tries > 10:
                        break
                else:
                    branch = Branch(parent_branch_block, settings=settings, size=branch_size, polar_angle=polar_angle, azimuthal_angle=azimuthal_angle,
                                    width=max(parent_branch.width - 1, 1), parent=parent_branch)
                    parent_branch.child_branches.append(branch)
                    self.all_branches.append(branch)
                    new_branches.append(branch)
                    continue

        return new_branches

    def make_leaves(self, branch: Branch, start_from: int, density: float, size: int):
        branch_leaf_density = np.zeros_like(self.leaf_probabilities)
        for i, point in enumerate(branch.main_voxels):
            if i < len(branch.main_voxels) - start_from:
                continue
            branch_leaf_density[tuple(point)] = density

        for _ in range(size):
            branch_leaf_density = grey_dilation_with_float_footprint(branch_leaf_density,
                                                                     footprint=self.settings.leaf_footprint)

        self.leaf_probabilities += branch_leaf_density

    def build(self, editor: Editor):
        leaf_blocks = [Block(leaf_name, states={"persistent": "true"}) for leaf_name in self.settings.leaf_types]
        wood_blocks = [Block(wood_name) for wood_name in self.settings.wood_types]

        placeList(editor, self.leaves, leaf_blocks)

        editor.flushBuffer()

        placeList(editor, self.trunk.branch_voxels, wood_blocks)

        for branch in self.all_branches:
            placeList(editor, branch.branch_voxels, wood_blocks)


