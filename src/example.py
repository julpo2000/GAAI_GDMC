#!/usr/bin/env python3


from glm import ivec3
from mc.block import Block
from mc.geometry import placeArea, placeCuboid, placeLine
from mc.interface import getBuildArea, Interface
from mc.vectorUtil import Area, Transform, rotatedAreaTransform

from models import testShape


def main():
    buildArea = getBuildArea()

    itf = Interface(Transform(buildArea.offset))

    testShape.build(itf)




if __name__ == '__main__':
    main()