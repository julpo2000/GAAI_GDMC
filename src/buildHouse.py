#!/usr/bin/env python3

# This file contains some debug code that builds a house.
# Because of Python's import rules, this has to be in the main directory. Annoying, I know.

import numpy as np
from glm import ivec3

from mc.vectorUtil import Transform, addY
from mc.interface import Interface, getBuildArea, getWorldSlice

import models

from structures import house


def main():
    # Get the build area
    build_area = getBuildArea()
    build_rect = build_area.toRect()

    # Create an interface relative to the build area
    itf = Interface(Transform(addY(build_rect.offset, 0)), buffering=False)

    # Get the maximum height in the build area
    world_slice = getWorldSlice(build_rect)
    height = np.max(world_slice.heightmaps["MOTION_BLOCKING_NO_LEAVES"])

    # Build a house
    wall_models      = [models.wall3Sign, models.wall3Window]
    wall_models_base = []#[models.wall3Base]
    house.build(itf, Transform(ivec3(0, height, 0)), ivec3(2, 3, 2), wall_models, wall_models_base)


if __name__ == '__main__':
    main()
