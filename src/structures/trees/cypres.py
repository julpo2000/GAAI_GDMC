import copy
import random

from glm import ivec2, ivec3

from util.range import Range

from gdpc.vector_tools import NORTH, SOUTH, EAST, WEST, UP, XYZ, XZ, Box
from gdpc.transform import Transform
from gdpc.block import Block
from mc.legacy_functions import mix_blocks_into_palette
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.legacy_functions import placeCornerPillars

from structures.trees.bee_nest import get_bee_nest



class Cypres:
    SIZE = ivec2(5, 5)

    def __init__(self, wood):
        self.wood = wood
        self.log = Block(f"{wood}_log")
        self.stripped = Block(f"stripped_{wood}_log")
        self.fence = Block(f"{wood}_fence")
        self.leaf = Block(f"{wood}_leaves", states={"persistent": "true"})


    def build(self, editor: Editor):
        editor.transform.push(Transform(XZ))
        if bool(random.getrandbits(1)):
            WideCypres(self.wood).build(editor)
        else:
            NarrowCypres(self.wood).build(editor)
        editor.transform.pop(Transform(XZ))


class NarrowCypres(Cypres):
    def build(self, editor: Editor):
        main_height = random.randint(6,12)
        top_height = random.randint(1,3)
        # main leaves
        area = Box(size=ivec3(3,main_height,3))
        main_block =  mix_blocks_into_palette(str(self.leaf), random.randint(3,6), str(self.fence), 1)
        placeBox(editor, area, main_block)
        # bee nest
        if random.uniform(0.0, 1.0) < 0.35:
            self.build_bee_nest(editor, main_height)
        # Corners
        leaf_air = mix_blocks_into_palette(str(self.leaf), 2, "air", 1)
        placeCornerPillars(editor, area, leaf_air)
        # trunk
        area = Box(XZ, ivec3(1,main_height,1))
        log = self.log if bool(random.getrandbits(1)) else self.stripped
        placeBox(editor, area, log)
        # top leaves
        area = Box(XZ + UP * main_height, XYZ + UP * top_height)
        placeBox(editor, area, self.leaf)

    def build_bee_nest(self, editor, main_height):
        dir = random.randint(0,3)
        bee_height = random.randint(1,main_height-1)

        editor.transform.push(Transform(XZ, dir)) # into the trunk
        editor.placeBlock(NORTH + UP * bee_height, get_bee_nest())
        editor.transform.pop(Transform(XZ, dir))



class WideCypres(Cypres):
    def build(self, editor: Editor):
        self.editor = editor
        # Add some bottom trunk spacing
        t = copy.deepcopy(editor.transform)
        bottom_trunk_height = random.randint(1,3)
        editor.transform.push(Transform(UP * bottom_trunk_height))
        # Build all leaf sections
        bottom_leaves_height = self.build_plus_shaped_leaves(Range(0,2))
        mid_leaves_height = self.build_mid_leaves()
        top_leaves_height = self.build_plus_shaped_leaves(Range(2,4))
        self.build_peak_leaves()
        # Finally, build the trunk
        editor.transform = t
        log = self.log if bool(random.getrandbits(1)) else self.stripped
        trunk_height = bottom_trunk_height + bottom_leaves_height + mid_leaves_height + top_leaves_height
        trunk_ground_penetration = 2
        area = Box(ivec3(1,-trunk_ground_penetration,1), ivec3(1,trunk_height+trunk_ground_penetration,1))
        placeBox(editor, area, log)


    def build_peak_leaves(self):
        peak_leaves_height = random.randint(3,5)
        area = Box(XZ, ivec3(1,peak_leaves_height,1))
        placeBox(self.editor, area, self.leaf)


    def build_mid_leaves(self):
        mid_leaves_height = random.randint(6,12)
        area = Box(size=ivec3(3,mid_leaves_height,3))
        placeBox(self.editor, area, self.leaf)
        # mid leaves corners
        leaf_air = mix_blocks_into_palette(str(self.leaf), 4, "air", 1)
        placeCornerPillars(self.editor, area, leaf_air)
        # mid side leaves
        leaf_air = mix_blocks_into_palette(str(self.leaf), 4, "air", 1)
        area = Box(UP + WEST + SOUTH, ivec3(1,mid_leaves_height-2,1))
        for i in range(4):
            placeBox(self.editor, area, leaf_air)
            self.editor.transform.push(Transform(EAST*2, 1))
        self.editor.transform.push(Transform(UP * mid_leaves_height))
        return mid_leaves_height


    def build_plus_shaped_leaves(self, height: Range):
        height = random.randint(height.min,height.max)
        if height != 0:
            area = Box(size=ivec3(3,height,3))
            placeBox(self.editor, area, self.leaf)
            placeCornerPillars(self.editor, area, Block("air"))
        self.editor.transform.push(Transform(UP * height))
        return height
