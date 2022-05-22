#!/usr/bin/env python3

# This file contains some debug code that builds a house.
# Because of Python's import rules, this has to be in the main directory. Annoying, I know.

import numpy as np
from glm import ivec2, ivec3

from mc.vectorUtil import Area, Rect, Transform, addY
from mc.interface import Interface, getBuildArea, getWorldSlice
from mc.worldData import WorldData

from structures import house


def main():
    # Get the build area
    build_area = getBuildArea()
    build_rect = build_area.toRect()

    # Create an interface relative to the build area
    itf = Interface(Transform(addY(build_rect.offset, 0)), buffering=True)

    # Get the maximum height in the build area
    world_data = WorldData(build_rect, False)
    height = np.max(world_data.heightmap)

    # Build a house
    house.build_in_plot(itf, world_data, Rect(ivec2(0,0), ivec2(20,15)), height + 3, ivec2(15, 0), "")


if __name__ == '__main__':
    main()
