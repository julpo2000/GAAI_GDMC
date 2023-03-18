import numpy as np
from gdpc.geometry import placeBox
from gdpc.vector_tools import *
from structures.furniture.small_objects import *

class Piano:
    size = ivec3(6,3,5)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.button = f"{self.wood_type}_button"
        self.sign = f"{self.wood_type}_wall_sign"
    
    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        self.construct_chair()
        self.construct_keyboard()
        self.construct_body()
        self.construct_casing()

    def construct_chair(self):
        chair = self.start + EAST + 2 * SOUTH
        self.editor.placeBlock(chair, Block(self.stairs, states={"facing": "west"}))
        self.construct_chair_arms(chair)

    def construct_chair_arms(self, loc):
        self.editor.placeBlock(loc + SOUTH, Block(self.sign,states={"facing": "south"}))
        self.editor.placeBlock(loc + NORTH, Block(self.sign,states={"facing": "north"}))

    def construct_keyboard(self):
        loc = self.start + 3 * EAST + SOUTH
        notes = self.compose_chord()
        for i in range(3):
            base = loc + i * SOUTH
            self.editor.placeBlock(base, Block("scaffolding"))
            self.editor.placeBlock(base + UP, Block("note_block",states={"note": notes[i]}))
            # Middle button
            if (i == 1):
                self.editor.placeBlock(base + UP + WEST, Block(self.button, states={"facing": "west", "face": "wall"}))

    def compose_chord(self):
        # Minecraft note blocks have 25 notes.
        # The third of a triad is at note 7
        root = np.random.randint(25-7)

        if (np.random.uniform() < 0.5):
            # Major chord
            return [root, root+4, root+7]
        else:
            # Minor chord
            return [root, root+3, root+7]

    def construct_body(self):
        bottom_left = self.start + 4 * EAST + SOUTH
        top_right = bottom_left + 2 * SOUTH + 2 * UP
        # Both sides.
        area = Box(bottom_left, top_right - bottom_left + XYZ)
        placeBox(self.editor, area, Block(self.planks))
        # Overwrite middle section.
        self.editor.placeBlock(bottom_left + SOUTH + UP, Block("lectern",states={"facing": "west", "has_book": "true"}))
        self.editor.placeBlock(bottom_left + SOUTH + 2 * UP, Block(self.slab, states={"type": "top"}))

    def construct_casing(self):
        self.construct_casing_back()
        self.construct_casing_sides()

    def construct_casing_sides(self):
        casing_side = self.start + 3 * EAST
        self.construct_casing_side(casing_side, "north")
        self.construct_casing_side(casing_side + 4 * SOUTH, "south")

    def construct_casing_back(self):
        bottom_left = self.start + 5 * EAST + SOUTH
        top_right = bottom_left + 2 * SOUTH + 2 * UP
        area = Box(bottom_left, top_right - bottom_left + XYZ)
        placeBox(self.editor, area, Block(self.trapdoor, states={"facing": "east", "open": "true"}))
    
    def construct_casing_side(self, loc, dir):
        area = Box(loc, (2 * UP + EAST) + XYZ)
        placeBox(self.editor, area, Block(self.trapdoor, states={"facing": dir, "open": "true"}))
        # Gap next to keyboard.
        self.editor.placeBlock(loc + 2 * UP, Block("air"))
