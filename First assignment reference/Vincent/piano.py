# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Piano:
    size = np.array([6,3,5])

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.button = f"{self.wood_type}_button"
        self.sign = f"{self.wood_type}_wall_sign"
    
    def construct(self, loc):
        self.start = loc
        self.construct_chair()
        self.construct_keyboard()
        self.construct_body()
        self.construct_casing()

    def construct_chair(self):
        chair = self.start + vec.LEFT + 2 * vec.FORWARD
        place_block(chair, f"{self.stairs}[facing=west]")
        self.construct_chair_arms(chair)

    def construct_chair_arms(self, loc):
        place_block(loc + vec.FORWARD, f"{self.sign}[facing=south]")
        place_block(loc + vec.BACK, f"{self.sign}[facing=north]")

    def construct_keyboard(self):
        loc = self.start + 3 * vec.LEFT + vec.FORWARD
        notes = self.compose_chord()
        for i in range(3):
            base = loc + i * vec.FORWARD
            place_block(base, "scaffolding")
            place_block(base + vec.UP, f"note_block[note={notes[i]}]")
            # Middle button
            if (i == 1):
                place_block(base + vec.UP + vec.RIGHT, f"{self.button}[face=wall,facing=west]")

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
        bottom_left = self.start + 4 * vec.LEFT + vec.FORWARD
        top_right = bottom_left + 2 * vec.FORWARD + 2 * vec.UP
        # Both sides.
        place_blocks(bottom_left, top_right, self.planks)
        # Overwrite middle section.
        place_block(bottom_left + vec.FORWARD + vec.UP, "lectern[has_book=true,facing=west]")
        place_block(bottom_left + vec.FORWARD + 2 * vec.UP, f"{self.slab}[type=top]")

    def construct_casing(self):
        self.construct_casing_back()
        self.construct_casing_sides()

    def construct_casing_sides(self):
        casing_side = self.start + 3 * vec.LEFT
        self.construct_casing_side(casing_side, "north")
        self.construct_casing_side(casing_side + 4 * vec.FORWARD, "south")

    def construct_casing_back(self):
        bottom_left = self.start + 5 * vec.LEFT + vec.FORWARD
        top_right = bottom_left + 2 * vec.FORWARD + 2 * vec.UP
        place_blocks(bottom_left, top_right, f"{self.trapdoor}[open=true,facing=east]")
    
    def construct_casing_side(self, loc, dir):
        place_blocks(loc, loc + 2 * vec.UP + vec.LEFT, f"{self.trapdoor}[open=true,facing={dir}]")
        # Gap next to keyboard.
        place_block(loc + 2 * vec.UP, "air")
