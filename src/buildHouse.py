#!/usr/bin/env python3

# This file contains some debug code that builds a house.
# Because of Python's import rules, this has to be in the main directory. Annoying, I know.

import numpy as np
from glm import ivec2, ivec3

from gdpc.vector_tools import Box, Rect, addY
from gdpc.transform import Transform
from gdpc.editor import Editor
from mc.worldData import WorldData

from structures import house


def main():
    # Get the build area
    build_area = Editor().getBuildArea()
    build_rect = build_area.toRect()

    # Get the maximum height in the build area
    world_data = WorldData(build_rect, False)
    height = np.max(world_data.heightmap)

    # Create an interface relative to the build area
    editor = Editor(Transform(addY(build_rect.offset, height)), buffering=True)

    # Build a house
    house.build_in_plot(editor, world_data, Rect(ivec2(0,0), ivec2(20,15)), 0, ivec2(15, 0))


if __name__ == '__main__':
    main()
