# Vincent Prins, s1935763

import copy
import numpy as np
from interior import Interior
from roof import Roof
import vectors as vec
from place_blocks import *
from random_generators import *

class House:
    def __init__(self, start, size_x, size_z):
        floors = np.random.randint(1,4)
        self.box_height = np.random.randint(4,7)
        box_end = np.add(start, [size_x,0,size_z])
        place_blocks(start - vec.XYZ, box_end + self.box_height * vec.UP + vec.XZ, "air")
        stone_palette = random_stone_palette()
        wood_type = random_wood_type()
        log_type = random_log_type(wood_type)
        glass_type = "_stained_glass" if np.random.uniform() < 0.5 else "_stained_glass_pane"
        glass_palette = [colour + glass_type for colour in random_colour_palette(2)]
        wall_palette = random_tudor_palette()
        
        level_start = start
        level_end = box_end
        palette = stone_palette
        place_paletted_blocks(start + vec.DOWN, box_end + vec.DOWN, stone_palette)
        place_paletted_blocks(start + 2 * vec.DOWN - vec.XZ, box_end + 20 * vec.DOWN + vec.XZ, stone_palette)
        ladder_start = None
        for i in range(floors):
            ladder_start = self.buildSupportedPalettedBox(level_start, level_end, palette, stone_palette, wood_type, log_type, glass_palette, i+1 != floors, ladder_start)
            level_start = np.add(level_start, [-1, self.box_height+1, -1])
            level_end = np.add(level_end, [1, self.box_height+1, 1])
            palette = wall_palette
            # For new floor
            self.box_height = np.random.randint(4,7)

        Roof(level_start, level_end, wood_type, palette, stone_palette, log_type)


    def buildSupportSection(self, start, end, dir, wood_type, log_type, glass_palette, has_planks):
        length = np.subtract(end, start)
        length = max(length[0], length[2])

        front_bottom = start
        front_top = [start[0], end[1], start[2]]
        back_bottom = [end[0], start[1], end[2]]
        back_top = end

        window_skip = None
        log_tag = None
        stairs_tag = None
        if(start[0] == end[0]):
            log_tag = "[axis=z]"
            window_skip = [0,1,2]
            if(dir[0] == 1):
                stairs_tag = "facing=east"
            else:
                stairs_tag = "facing=west"
        else:
            log_tag = "[axis=x]"
            window_skip = [2,1,0]
            if(dir[2] == 1):
                stairs_tag = "facing=south"
            else:
                stairs_tag = "facing=north"
            

        # Upper beam.
        place_blocks(front_top, back_top, log_type + log_tag)
        # Front support.
        place_blocks(front_bottom, front_top, log_type)
        # Back support.
        place_blocks(back_bottom, back_top, log_type)
        # Support stairs & slabs (from the planks wood type).
        if (has_planks):
            front_top_stairs = np.subtract(front_top, dir)
            back_top_stairs = np.subtract(back_top, dir)
            stair_type = f"{wood_type}_stairs[half=top,{stairs_tag}]"
            slab_type = stair_type.replace("stairs", "slab").replace(f",{stairs_tag}","").replace("half", "type")
            slab_dir = copy.deepcopy(dir)
            slab_dir[0], slab_dir[2] = slab_dir[2], slab_dir[0]
            # Slabs.
            place_blocks(np.subtract(front_top_stairs, slab_dir), np.add(back_top_stairs, slab_dir), slab_type)
            place_blocks(np.add(front_top_stairs, slab_dir), np.subtract(back_top_stairs, slab_dir), slab_type)
            # Stairs.
            place_blocks(front_top_stairs, front_top_stairs, stair_type)
            place_blocks(back_top_stairs, back_top_stairs, stair_type)
        # Glass.
        if (length < 7):
            front_bottom_glass = np.add(np.add(front_bottom, dir), window_skip)
            back_top_glass = np.subtract(np.add(back_top, dir), np.add(window_skip, [0,1,0]))
            placeCheckeredBlocks(front_bottom_glass, back_top_glass, glass_palette)


    def buildSupports(self, start, end, wood_type, log_type, glass_palette, has_planks=True):
        start_top = [start[0], end[1], start[2]]
        start_bottom = start
        right_bottom = [start[0], start[1], end[2]]
        right_top = [start[0], end[1], end[2]]
        left_bottom = [end[0], start[1], start[2]]
        left_top = [end[0], end[1], start[2]]

        # Determine how many x supports to use.
        x_length = end[0] - start[0] - 2
        x_divisor = 4
        for i in [5,6]:
            if(x_length%i==0):
                x_divisor = i
                break
        
        # Determine how many y supports to use.
        z_length = end[2] - start[2] - 2
        z_divisor = 4
        for i in [5,6]:
            if(z_length%i==0):
                z_divisor = i
                break

        
        # Build supports
        self.buildSupportSection(np.add(start_bottom, (1,0,0)), np.add(start_top, [x_length+1,0,0]), [0,0,1], wood_type, log_type, glass_palette, has_planks)
        for i in range(int(x_length/x_divisor)):
            self.buildSupportSection(np.add(start_bottom, (1 + i*x_divisor,0,0)), np.add(start_top, [i*x_divisor+x_divisor+1,0,0]), [0,0,1], wood_type, log_type, glass_palette, has_planks)

        self.buildSupportSection(np.add(right_bottom, (1,0,0)), np.add(right_top, [x_length+1,0,0]), [0,0,-1], wood_type, log_type, glass_palette, has_planks)
        for i in range(int(x_length/x_divisor)):
            self.buildSupportSection(np.add(right_bottom, (1 + i*x_divisor,0,0)), np.add(right_top, [i*x_divisor+x_divisor+1,0,0]), [0,0,-1], wood_type, log_type, glass_palette, has_planks)

        self.buildSupportSection(np.add(start_bottom, (0,0,1)), np.add(start_top, [0,0,z_length+1]), [1,0,0], wood_type, log_type, glass_palette, has_planks)
        for i in range(int(z_length/z_divisor)):
            self.buildSupportSection(np.add(start_bottom, (0,0,1 + i*z_divisor)), np.add(start_top, [0,0,i*z_divisor+z_divisor+1]), [1,0,0], wood_type, log_type, glass_palette, has_planks)
            
        self.buildSupportSection(np.add(left_bottom, (0,0,1)), np.add(left_top, [0,0,z_length+1]), [-1,0,0], wood_type, log_type, glass_palette, has_planks)
        for i in range(int(z_length/z_divisor)):
            self.buildSupportSection(np.add(left_bottom, (0,0,1 + i*z_divisor)), np.add(left_top, [0,0,i*z_divisor+z_divisor+1]), [-1,0,0], wood_type, log_type, glass_palette, has_planks)        

        # Corner planks
        if (has_planks):
            planks = f"{wood_type}_planks"
            place_block(start_top, planks)
            place_block(right_top, planks)
            place_block(left_top, planks)
            place_block(end, planks)
        

        





    def buildSupportedPalettedBox(self, start, end, box_palette, ceiling_palette, wood_type, log_type, glass_palette, has_planks, ladder_start):
        
        support_start = start
        support_end = np.add(end, (0,self.box_height,0))
        box_start_bottom = np.add(start, (1,0,1))
        box_end = np.add(support_end, (-1,0,-1))

        # Walls
        place_paletted_hollow_box(box_start_bottom, box_end, box_palette)
        
        # Add ceiling
        box_start_top = np.add(box_start_bottom, [0,self.box_height,0])
        place_paletted_blocks(box_start_top, box_end, ceiling_palette)
        self.buildSupports(support_start, support_end, wood_type, log_type, glass_palette, has_planks)
        # Interior
        interior = Interior(box_start_bottom + vec.XZ,box_end, wood_type, log_type, self.box_height, ladder_start)
        ladder_start = interior.ladder_start
        # t = Table(box_start_bottom + [1,0,1], wood_type)
        # t2 = Table(box_start_bottom + [1,0,4], wood_type)
        # t.construct()
        # t2.construct()
        # TODO return ladder loc
        return ladder_start
