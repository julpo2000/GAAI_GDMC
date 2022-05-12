#!/usr/bin/env python3

import random
from glm import ivec3
from mc.block import Block
from mc.model import Model
from mc.geometry import placeArea, placeCuboid, placeLine
from mc.interface import getBuildArea, Interface
from mc.vectorUtil import Area, Transform, rotatedAreaTransform
from agents.world import World
from util.util import eprint, filledList

from models import wall3Sign, stairs, wall3Window, wall3Base, wall3Door

####################################################################################################

def getRandom(list):
    return random.choice(list)


def rotate(itf, model):
    itf.transform.translation = itf.transform.apply(ivec3(model.size.x//2,0,model.size.x//2))
    itf.transform.rotation = (itf.transform.rotation + 1) % 4


def buildFloor(itf, length, width):
    itf.transform.push(Transform(ivec3(1, -1, 3)))

    block = Block("minecraft:spruce_planks")
    blocks = filledList(length, filledList(1, filledList(width, block)))
    floor = Model(ivec3(length, 1, width), blocks)
    floor.build(itf)

    itf.transform.pop(Transform(ivec3(1, -1, 3)))


def buildWalls(itf, length, width, height, models, base = False):
    for _ in range(height):
        for _ in range(2):
            for _ in range(length):
                model = getRandom(models)
                model.build(itf)
                itf.transform.translation = itf.transform.apply(ivec3(model.size.x-1,0,0))
            rotate(itf, model)

            for _ in range(width):
                model = getRandom(models)
                model.build(itf)
                itf.transform.translation = itf.transform.apply(ivec3(model.size.x-1,0,0))
            rotate(itf, model)

        itf.transform.translation = itf.transform.apply(ivec3(0,model.size.y,0))
        if base:
            itf.transform.push(Transform(ivec3(0,-1,0)))
        buildFloor(itf, length*(model.size.x - 1) - 1, width*(model.size.x - 1) - 1)
        if base:
            itf.transform.pop(Transform(ivec3(0,-1,0)))

####################################################################################################

def main():
    buildarea = getBuildArea()
    itf = Interface(Transform(buildarea.offset))

    length = 3
    width = 2
    height = 2

    models = [wall3Base]
    buildWalls(itf, length, width, 1, models, True)
    itf.transform.translation = itf.transform.apply(ivec3(0,-1, 0))

    models = [wall3Sign, wall3Window]
    buildWalls(itf, length, width, height, models)


if __name__ == '__main__':
    main()
