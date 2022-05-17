#!/usr/bin/env python3

import os

from glm import ivec2, ivec3
from mc.interface import Interface, getBuildArea
from mc.vectorUtil import Rect, Transform, addY
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw
from structures.sawmill.sawmill import Sawmill


script_dir = os.path.dirname(os.path.realpath(__file__))


def main():
    # get build area and start build interface
    build_rect = getBuildArea().toRect()
    print(f"Build area: {build_rect}")
    itf = Interface(buffering=True)
    area_start = addY(build_rect.begin, 0)
    itf.transform.push(Transform(area_start))
    build_structure(itf)
    

def build_structure(itf):
    itf.transform.push(Transform(ivec3(15,0,15)))
    itf.transform.push(Transform(ivec3(), 3))

    # structure = BindedLogs()
    # rect = Rect(ivec2(0,0), ivec2(6,5))
    # floorY = 4
    # structure.build(itf, rect, floorY, "spruce")
    # structure = Saw()
    # itf.transform.push(Transform(ivec3(10,0,0)))
    # rect = Rect(ivec2(0,0), ivec2(6,3))
    # structure.build(itf, rect, floorY, "birch")

    structure = Sawmill()
    rect = Rect(ivec2(0,0), ivec2(15,15))
    floorY = 4
    structure.build(itf, rect, floorY)


if __name__ == '__main__':
    main()


# /setbuildarea ~ 1 ~ ~200 ~40 ~200
# snakeviz cprofile/runtime_analysis.prof
