import numpy as np
from gdpc.vector_tools import *
from structures.furniture.small_objects import *

class MetalWorkshop:
    size = ivec3(2,2,2)

    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        for x in range(2):
            for z in range(2):
                current = self.start + x * SOUTH + z * EAST
                if (np.random.uniform() < 0.6):
                    self.editor.placeBlock(current, Block("smithing_table"))
                    if (np.random.uniform() < 0.666):
                        if (np.random.uniform() < 0.5):
                            self.editor.placeBlock(current + UP, Block("grindstone", states={"face": "floor"}))
                        else:
                            self.editor.placeBlock(current + UP, Block("stonecutter"))

                else:
                    if (np.random.uniform() < 0.4):
                        self.editor.placeBlock(current, Block("anvil"))
                    else:
                        ArmourStand.build(self.editor, current)
