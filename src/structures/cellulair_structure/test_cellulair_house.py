#!/usr/bin/env python3
import os
import random
from copy import copy

from glm import ivec2
from agents.plot import Plot
from gdpc.editor import Editor
from gdpc.vector_tools import Rect, addY
from gdpc.transform import Transform
from mc.worldData import WorldData
from structures.cellulair_structure.cellulair_test_house import CellTestHouse


def main():
    editor = Editor(multithreading=True, buffering=True)
    build_rect = editor.getBuildArea().toRect()
    world_data = WorldData(build_rect.dilated(dilation=3), debug_plot=False)
    world_data.wood_types.append("spruce")
    print(f"Build area: {build_rect}")

    floorY = 85  # 4 for superflat
    editor.transform.push(Transform(addY(build_rect.begin, floorY)))
    world_data.wood_types = ["oak", "birch", "spruce", "acacia", "dark_oak", "jungle"]
    plot = Plot(Rect(offset=build_rect.begin, size=build_rect.size), door=build_rect.begin + ivec2(10, 0), road_id=0, height=0,
                road_edge=build_rect.begin + ivec2(10, -10), name="")
    test_building(world_data, editor, plot)


def test_building(world_data, editor, plot):
    struct = CellTestHouse(world_data, plot=plot)
    struct.build(editor)


if __name__ == '__main__':
    main()


