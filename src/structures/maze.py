import random
from glm import ivec3
from agents.plot import Plot
from mc.interface import Interface
from mc.vectorUtil import Rect, rotatedAreaTransform
from structures.cell_house.cell_kernels import *
from structures.cell_house.cell_simulator import CellSimulator
from mc.block import Block
import numpy as np
from structures.util import get_random_wood_type

class Maze:
    height = 3

    def build(self, itf: Interface, plot: Plot, world_data):
        self.size = plot.rect.size
        self.block = Block(f"{get_random_wood_type(world_data)}_leaves",otherData="persistent=true")
        map = self.build_map()
        random_rotation = random.randint(0,3)
        t = rotatedAreaTransform(plot.rect.toArea(plot.height), random_rotation)
        itf.transform.push(t)
        self.place_blocks_from_map(itf, map)
        itf.transform.pop(t)


    def build_map(self):
        sim = CellSimulator(n=self.size, agents=[])
        prev_sum = 0
        while np.sum(sim.map) != prev_sum:
            prev_sum = np.sum(sim.map)
            sim.agents = [MazeCarver1()]
            sim.run(1)
            sim.agents = [MazeCarver2()]
            sim.run(1)
        sim.map[0,1] = 1
        sim.map[-1,-2] = 1
        return sim.map


    def place_blocks_from_map(self, itf, map):
        rect = Rect(size=self.size)
        for point in rect.inner:
            block_int = map[point.x,point.y]

            # clear with air
            for y in range(self.height):
                itf.placeBlock(ivec3(point.x,y,point.y), Block("air"))

            if block_int == 0:
                for y in range(self.height):
                    itf.placeBlock(ivec3(point.x,y,point.y), self.block)
            itf.placeBlock(ivec3(point.x,-1,point.y), Block("cobblestone"))
            