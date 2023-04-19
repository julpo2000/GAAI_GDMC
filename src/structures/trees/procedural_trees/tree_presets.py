import math
import numpy as np
import copy

from structures.trees.procedural_trees.tree_settings import TreeSettings, DynamicBranchSettings

DEFAULT_LARGE_OAK = TreeSettings(
    width = 3,
    size = 45,
    random_seed = None,

    leaf_types = ["oak_leaves", "birch_leaves", "dark_oak_leaves", "jungle_leaves"],
    wood_types =  ["oak_wood", "mangrove_wood", "mangrove_wood", "mangrove_wood",
                   "dark_oak_wood", "dark_oak_wood", "dark_oak_wood"],


    trunk_polar_angle = 0.2 * math.pi,
    trunk_azimuthal_angle = math.tau,

    branch_generations = 2,
    branch_density = 0.3,
    leaf_density = 0.9,
    leaf_ball_size = 1,
    leaf_ball_start_loc = 2,

    leaf_footprint = np.flip(np.swapaxes([[[0, 0, 0], [0, 1, 0], [0, 0, 0]],
                                          [[0, 1, 0], [1, 1, 1], [0, 1, 0]],
                                          [[0, 0, 0], [0, 0.6, 0], [0, 0, 0]]],
                                         0, 1)),

    branch_settings = DynamicBranchSettings(
        # distance along branch at which child branches start
        branches_start_at_multiplier=0.28,
        max_nr_branches_multiplier=0.7,
        # distance in blocks between the end_points of branches
        min_distance_between_branches=5,

        # branch length
        max_branch_length_multiplier=0.5,
        min_branch_length_multiplier=0.25,
        max_branch_length_addition=2,
        min_branch_length_addition=2,

        # branches are first attempted to be made not within a certain margin of the previous branch
        previous_angle_margin=0.4 * math.pi,

        # how horizontal the branches are, 0.5pi is horizontal, 0 is straight up
        min_polar_angle=0.4 * math.pi,
        max_polar_angle=0.45 * math.pi,

        polar_bendiness=0.15 * math.pi,
        azimuthal_bendiness=0.25 * math.pi,

        root_intensity=0.5
    )
)

DEFAULT_MEDIUM_OAK = copy.deepcopy(DEFAULT_LARGE_OAK)
DEFAULT_MEDIUM_OAK.size = 25
DEFAULT_MEDIUM_OAK.width = 2
DEFAULT_MEDIUM_OAK.branch_density = 0.4


DEFAULT_SMALL_OAK = copy.deepcopy(DEFAULT_MEDIUM_OAK)
DEFAULT_SMALL_OAK.size = 15
DEFAULT_SMALL_OAK.width = 1
DEFAULT_SMALL_OAK.branch_density = 0.8
DEFAULT_SMALL_OAK.wood_types = ["oak_wood"]
DEFAULT_SMALL_OAK.branch_settings.min_distance_between_branches = 3
DEFAULT_SMALL_OAK.branch_settings.max_branch_length_multiplier = 0.7
DEFAULT_SMALL_OAK.branch_settings.min_branch_length_multiplier = 0.4

DEFAULT_MASSIVE_OAK = copy.deepcopy(DEFAULT_LARGE_OAK)
DEFAULT_MASSIVE_OAK.size = 80
DEFAULT_MASSIVE_OAK.width = 4


DEFAULT_MEDIUM_BIRCH = TreeSettings(
    width = 2,
    size = 25,
    random_seed = None,

    leaf_types = ["birch_leaves"],
    wood_types =  ["birch_wood"],


    trunk_polar_angle = 0.05 * math.pi,
    trunk_azimuthal_angle = math.pi,

    branch_generations = 1,
    branch_density = 0.5,
    leaf_density = 0.9,
    leaf_ball_size = 2,
    leaf_ball_start_loc = 0,

    leaf_footprint = np.flip(np.swapaxes([[[0, 0, 0], [0, 1, 0], [0, 0, 0]],
                                          [[0, 1, 0], [1, 1, 1], [0, 1, 0]],
                                          [[0, 0, 0], [0, 1, 0], [0, 0, 0]]],
                                         0, 1)),

    branch_settings = DynamicBranchSettings(
        # distance along branch at which child branches start
        branches_start_at_multiplier=0.2,
        max_nr_branches_multiplier=0.7,
        # distance in blocks between the end_points of branches
        min_distance_between_branches=4,

        # branch length
        max_branch_length_multiplier=0.5,
        min_branch_length_multiplier=0.4,
        max_branch_length_addition=2,
        min_branch_length_addition=2,

        # branches are first attempted to be made not within a certain margin of the previous branch
        previous_angle_margin=0.4 * math.pi,

        # how horizontal the branches are, 0.5pi is horizontal, 0 is straight up
        min_polar_angle=0.2 * math.pi,
        max_polar_angle=0.3 * math.pi,

        polar_bendiness=0.1 * math.pi,
        azimuthal_bendiness=0.1 * math.pi,

        root_intensity=0.05
    )
)

DEFAULT_LARGE_BIRCH = copy.deepcopy(DEFAULT_MEDIUM_BIRCH)
DEFAULT_LARGE_BIRCH.size = 45
DEFAULT_LARGE_BIRCH.width = 3

DEFAULT_SMALL_BIRCH = copy.deepcopy(DEFAULT_MEDIUM_BIRCH)
DEFAULT_SMALL_BIRCH.size = 15
DEFAULT_SMALL_BIRCH.width = 1

DEFAULT_MEDIUM_SPRUCE = TreeSettings(
    width = 2,
    size = 25,
    random_seed = None,

    leaf_types = ["spruce_leaves"],
    wood_types =  ["spruce_wood"],


    trunk_polar_angle = 0.0 * math.pi,
    trunk_azimuthal_angle = math.pi,

    branch_generations = 1,
    branch_density = 1,
    leaf_density = 1,
    leaf_ball_size = 0,
    leaf_ball_start_loc = 2,

    leaf_footprint = np.flip(np.swapaxes([[[0, 0, 0], [0, 1, 0], [0, 0, 0]],
                                          [[0, 1, 0], [1, 1, 1], [0, 1, 0]],
                                          [[0, 0, 0], [0, 1, 0], [0, 0, 0]]],
                                         0, 1)),

    branch_settings = DynamicBranchSettings(
        # distance along branch at which child branches start
        branches_start_at_multiplier=0.3,
        max_nr_branches_multiplier=2,
        # distance in blocks between the end_points of branches
        min_distance_between_branches=3,

        # branch length
        max_branch_length_multiplier=0.30,
        min_branch_length_multiplier=0.25,
        max_branch_length_addition=2,
        min_branch_length_addition=2,

        # branches are first attempted to be made not within a certain margin of the previous branch
        previous_angle_margin=0.4 * math.pi,

        # how horizontal the branches are, 0.5pi is horizontal, 0 is straight up
        min_polar_angle=0.45 * math.pi,
        max_polar_angle=0.5 * math.pi,

        polar_bendiness=0.01 * math.pi,
        azimuthal_bendiness=0.01 * math.pi,

        root_intensity=0.0
    )
)

DEFAULT_LARGE_SPRUCE = copy.deepcopy(DEFAULT_MEDIUM_SPRUCE)
DEFAULT_LARGE_SPRUCE.size = 45
DEFAULT_LARGE_SPRUCE.width = 3

DEFAULT_SMALL_SPRUCE = copy.deepcopy(DEFAULT_MEDIUM_SPRUCE)
DEFAULT_SMALL_SPRUCE.size = 15
DEFAULT_SMALL_SPRUCE.width = 1



