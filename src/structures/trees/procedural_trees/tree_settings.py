import math
import random
from dataclasses import dataclass, field
from typing import List, Union

import numpy as np


@dataclass
class BranchSettings:
    # distance along branch at which child branches start
    branches_start_at: int

    max_nr_branches: int

    # distance in blocks between the end_points of branches
    min_distance_between_branches: int

    max_branch_length: int
    min_branch_length: int

    previous_angle_margin: float

    # how horizontal the branches are, 0.5pi is horizontal, 0 is straight up
    min_polar_angle: float
    max_polar_angle: float

    polar_bendiness: float = 0.2
    azimuthal_bendiness: float = 0.3

    root_intensity: float = 0.5



@dataclass
class DynamicBranchSettings:
    branches_start_at_multiplier: float
    max_nr_branches_multiplier: float

    min_distance_between_branches: int

    max_branch_length_multiplier: float
    min_branch_length_multiplier: float

    max_branch_length_addition: int = 2
    min_branch_length_addition: int = 2

    previous_angle_margin: float = 0.4 * math.pi

    min_polar_angle: float = 0.4 * math.pi
    max_polar_angle: float = 0.5 * math.pi

    polar_bendiness: float = 0.1 * math.pi
    azimuthal_bendiness: float = 0.1 * math.pi

    root_intensity: float = 0.5


@dataclass
class TreeSettings:
    width: int
    size: int
    random_seed: Union[int, None] = None
    random.seed(random_seed)

    leaf_types: List[str] = field(default_factory=lambda: ["oak_leaves"])
    wood_types: List[str] = field(default_factory=lambda: ["oak_wood"])


    trunk_polar_angle: float = 0.1 * math.pi * random.random()
    trunk_azimuthal_angle: float = random.random() * math.pi

    branch_generations: int = 2
    branch_density: float = 0.4  # 0-1 range
    leaf_density: float = 0.9  # 0-1 range
    leaf_ball_size: int = 1  # recommended: 0, 1 or 2
    leaf_ball_start_loc: int = 2  # number of blocks from end of branch that leaves spawn

    leaf_footprint: np.array = np.flip(np.swapaxes([[[0, 0, 0], [0, 1, 0], [0, 0, 0]],
                                          [[0, 1, 0], [1, 1, 1], [0, 1, 0]],
                                          [[0, 0, 0], [0, 0.6, 0], [0, 0, 0]]],
                                         0, 1))

    branch_settings: DynamicBranchSettings = DynamicBranchSettings(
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
    )



def get_branch_settings(size, settings: DynamicBranchSettings):
    return BranchSettings(
        # distance along branch at which child branches start
        branches_start_at=int(size * settings.branches_start_at_multiplier),
        max_nr_branches=int(size * settings.max_nr_branches_multiplier),
        # distance in blocks between the end_points of branches
        min_distance_between_branches=settings.min_distance_between_branches,

        # branch length
        max_branch_length=int(size * settings.max_branch_length_multiplier) + settings.max_branch_length_addition,
        min_branch_length=int(size * settings.min_branch_length_multiplier) + settings.min_branch_length_addition,

        # branches are first attempted to be made not within a certain margin of the previous branch
        previous_angle_margin=settings.previous_angle_margin,

        # how horizontal the branches are, 0.5pi is horizontal, 0 is straight up
        min_polar_angle=settings.min_polar_angle,
        max_polar_angle=settings.max_polar_angle,

        polar_bendiness=settings.polar_bendiness,
        azimuthal_bendiness=settings.azimuthal_bendiness,

        root_intensity=settings.root_intensity,
    )

