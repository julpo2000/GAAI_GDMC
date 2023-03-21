import random

import numpy as np
from glm import ivec3

from agents.world import World
from gdpc.block import Block
from gdpc.geometry import placeBox
from gdpc.editor import Editor
from gdpc.vector_tools import Box, UP, addY
from gdpc.transform import Transform
from mc.worldData import WorldData
from mc.legacy_functions import placeList

from agents.plot import Plot

from structures.cellulair_structure.cellulair_blueprint_generator import CellBlueprintGenerator
from structures.cellulair_structure.cellulair_stack_generator import CellStackGenerator
from structures.foundation import SolidFoundation
from structures.chimney import build_chimney


class CellTestHouse:
    def __init__(self, world: World, world_data: WorldData, plot: Plot):
        self.world_data = world_data
        self.plot = plot

        self.x_size = (plot.rect.size.x - 3) // 4
        self.z_size = (plot.rect.size.y - 3) // 4

        self.x_left_over = (plot.rect.size.x - 3) % 4
        self.z_left_over = (plot.rect.size.y - 3) % 4

        height_array = np.ones((self.x_size, self.z_size), dtype=np.int8)

        for _ in range((self.x_size + self.z_size) // 2):
            size_x = self.x_size // 3 + 1
            size_z = self.z_size // 3 + 1

            start_x = random.randrange(0, self.x_size - size_x + 1)
            start_z = random.randrange(0, self.z_size - size_z + 1)

            height_array[start_x:start_x+size_x, start_z:start_z+size_z] += 1

        if random.getrandbits(1):
            corner = random.choice([(0, 0), (-1, 0), (0, -1), (-1, -1)])
            height_array[corner[0], corner[1]] = 0

        # first the blueprint generator defines where doors, ladders and overarching architectural features need to go
        self.blueprint_generator = CellBlueprintGenerator(height_array, self.plot, self.world_data, world)
        blueprint, height_map, self.interiors, self.porch = self.blueprint_generator.make_blueprint()

        # then the stack generator deals with implementing the blueprint, dealing with all the model transforms
        # this returns a list of Stacks we can simply call the build functions on
        self.stack_generator = CellStackGenerator(blueprint, height_map)
        self.stacks = self.stack_generator.generate_stacks()
        self.air_areas = self.stack_generator.generate_air_area()

    def build(self, editor: Editor):
        padding_and_centering_offset = Transform(translation=ivec3(self.x_left_over // 2 - 4, 0, self.z_left_over // 2 - 4))
        editor.transform.push(padding_and_centering_offset)

        for area in self.air_areas:
            blocks = self.world_data.get_non_air_blocks(area.inner)
            placeList(editor, block=Block("air"), block_list=blocks)

        for block in self.porch:
            placeBox(editor, box=Box(offset=block + UP, size=ivec3(1, 1, 1) + UP*5), block=Block("air"))

        placeList(editor, self.porch, block=Block("polished_andesite"))

        # Build foundation
        foundation = SolidFoundation([Block(block_name) for block_name in ["stone_bricks", "cracked_stone_bricks"]])
        for area in self.air_areas:
            foundation.build(editor, self.world_data, area.toRect(), -1)

        for stack in self.stacks:
            if not stack.late_place:
                stack.build_cells(editor)

        for stack in self.stacks:
            if not stack.late_place:
                stack.build_roof(editor)

        for stack in self.stacks:
            if stack.late_place:
                stack.build_cells(editor)

        for stack in self.stacks:
            if stack.late_place:
                stack.build_roof(editor)

        for interior in self.interiors:
            interior.build(editor)

        sign = self.blueprint_generator.sign
        editor.placeBlock(addY(sign[1], 2), block=sign[0])

        # Build chimney (hacked in afterwards by Arthur)
        stack_height_max = max(len(stack.cells) for stack in self.stacks)
        chimney_stack_candidates = [stack for stack in self.stacks if len(stack.cells) == stack_height_max]
        chimney_stack = random.choice(chimney_stack_candidates)
        build_chimney(editor, chimney_stack.roof.roof_quarters[random.randrange(0,4)].transform * ivec3(2,2,2), 3)

        editor.transform.pop(padding_and_centering_offset)
