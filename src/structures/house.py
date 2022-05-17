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


class House:
    def __init__(self, length, width, height):
        self.length = length
        self.width = width
        self.height = height

    def build(self, itf, base, walls):       
        print(f"Building house at: {itf.transform.translation}")
        if base is not None:
            self.buildWalls(itf, base, True)
            itf.transform.push(Transform(ivec3(0,-1, 0)))
        self.buildWalls(itf, walls)
    
    def buildFloor(self, itf, length, width):
        itf.transform.push(Transform(ivec3(1, -1, 3)))

        block = Block("minecraft:spruce_planks")
        blocks = filledList(length, filledList(1, filledList(width, block)))
        floor = Model(ivec3(length, 1, width), blocks)
        print(f"Building floor at {itf.transform.translation}")
        floor.build(itf)

        itf.transform.pop(Transform(ivec3(1, -1, 3)))


    def buildWalls(self, itf, models, base = False):
        for _ in range(self.height):
            for _ in range(2):  # East/South, then West/North
                for _ in range(self.length):
                    model = getRandom(models)
                    #model.build(itf)
                    itf.transform.translation = itf.transform.apply(ivec3(model.size.x-1,0,0))
                rotate(itf, model)

                for _ in range(self.width):
                    model = getRandom(models)
                    #model.build(itf)
                    itf.transform.translation = itf.transform.apply(ivec3(model.size.x-1,0,0))
                rotate(itf, model)

            itf.transform.translation = itf.transform.apply(ivec3(0,model.size.y,0))
            if base:
                itf.transform.push(Transform(ivec3(0,-1,0)))
            self.buildFloor(itf, self.length*(model.size.x - 1) - 1, self.width*(model.size.x - 1) - 1)
            if base:
                itf.transform.pop(Transform(ivec3(0,-1,0)))
                break

####################################################################################################

def main():
    buildarea = getBuildArea()
    itf = Interface(Transform(buildarea.offset))

    h = House(2, 3, 2)
    base = [wall3Base]
    walls = [wall3Sign, wall3Window]
    h.build(itf, base, walls)


if __name__ == '__main__':
    main()
