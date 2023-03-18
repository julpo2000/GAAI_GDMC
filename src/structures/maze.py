import numpy as np
from glm import ivec3

from gdpc.vector_tools import Rect
from gdpc.block import Block
from gdpc.editor import Editor
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World
from structures.foundation import SolidFoundation

from structures.util import bottomToRoadTransform, get_random_wood_type
from structures.markov.markov_rule import MazeCarver1, MazeCarver2
from structures.markov.markov_simulator import MarkovSimulator


class Maze:
    height = 3

    def build(self, editor: Editor, world_data: WorldData, world: World, plot: Plot):
        maze_rect = plot.rect.eroded(1) # Leave some space to enter
        self.block = Block(f"{get_random_wood_type(world_data)}_leaves", states={"persistent": "true"})

        t, size = bottomToRoadTransform(maze_rect, world, plot.height, additional_rotation=1)
        self.size = size
        map = self.build_map()

        editor.transform.push(t)

        foundation = SolidFoundation(Block("cobblestone"), always_penetrate=True)
        foundation.build(editor, world_data, Rect(size=size), -1)

        self.place_blocks_from_map(editor, map)

        editor.transform.pop(t)


    def build_map(self):
        sim = MarkovSimulator(n=self.size, rules=[])
        prev_sum = 0
        while np.sum(sim.map) != prev_sum:
            prev_sum = np.sum(sim.map)
            sim.rules = [MazeCarver1()]
            sim.run(1)
            sim.rules = [MazeCarver2()]
            sim.run(1)
        sim.map[0,1] = 1
        sim.map[-1,-2] = 1
        return sim.map


    def place_blocks_from_map(self, editor: Editor, map: np.ndarray):
        rect = Rect(size=self.size)
        for point in rect.inner:
            block_int = map[point.x,point.y]

            # clear with air
            for y in range(self.height):
                editor.placeBlock(ivec3(point.x,y,point.y), Block("air"))

            if block_int == 0:
                for y in range(self.height):
                    editor.placeBlock(ivec3(point.x,y,point.y), self.block)
