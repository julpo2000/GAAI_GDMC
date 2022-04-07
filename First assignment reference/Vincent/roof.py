# Vincent Prins, s1935763

import numpy as np
import vectors as vec
from place_blocks import *
from random_generators import *

class Roof:
    def __init__(self, start, end, wood_type, wall_palette, chimney_palette, log_type):
        self.log_type = log_type
        start_bottom = np.array(start)
        end_bottom = np.array([end[0], start[1], end[2]])
        right_bottom = np.array([start[0], start[1], end[2]])
        left_bottom = np.array([end[0], start[1], start[2]])
        stair_type = wood_type + "_stairs"
        width = np.subtract(end, start)
        is_north_south = width[0] > width[2]
        width = np.minimum(width[0], width[2])
        half_width = int(width/2)

        left_dir = "south" if is_north_south else "east"
        right_dir = "north" if is_north_south else "west"

        self.construct_roofing(start_bottom, end_bottom, right_bottom, left_bottom, stair_type, is_north_south, half_width, left_dir, right_dir)
        self.construct_roof_walls(wood_type, wall_palette, start_bottom, end_bottom, right_bottom, left_bottom, is_north_south, half_width)
        self.construct_roof_ridge(wood_type, start_bottom, end_bottom, width, is_north_south, half_width)
        self.buildChimney(chimney_palette, half_width, start, end)

    def construct_roofing(self, start_bottom, end_bottom, right_bottom, left_bottom, stair_type, is_north_south, half_width, left_dir, right_dir):
        roofing_start_bottom = start_bottom + vec.DOWN
        roofing_end_bottom = end_bottom + vec.DOWN

        roofing_left_bottom = (left_bottom if is_north_south else right_bottom) + vec.DOWN
        roofing_right_bottom = (right_bottom if is_north_south else left_bottom) + vec.DOWN

        underroofing_start_bottom = start_bottom + [1,-1,1] if is_north_south else start_bottom + [1,-1,1]
        underroofing_end_bottom = end_bottom + [0,-1,-1] if is_north_south else left_bottom + [-1,-1,1]
        underroofing_left_bottom = left_bottom + [0,-1,1] if is_north_south else right_bottom + [1,-1,0]
        underroofing_right_bottom = right_bottom + [1,-1,-1] if is_north_south else end_bottom + [-1,-1,0]
        underroofing_dir = vec.RIGHT if is_north_south else vec.BACK

        # Roofing.
        for i in range(half_width+1):
            # Left
            roofing_increment = [0,i,i] if is_north_south else [i,i,0]
            roofing_decrement = [0,i,-i] if is_north_south else [-i,i,0]

            place_blocks(roofing_start_bottom + roofing_increment, roofing_left_bottom + roofing_increment, f"{stair_type}[facing={left_dir}]")
            if (i != half_width):
                underroofing_start = underroofing_start_bottom + roofing_increment
                underroof_type = f"{stair_type}[facing={right_dir},half=top]"
                place_blocks(underroofing_start, underroofing_start + underroofing_dir, underroof_type)
                underroofing_end = underroofing_left_bottom + roofing_increment
                place_blocks(underroofing_end, underroofing_end + underroofing_dir, underroof_type)
            # Right
            place_blocks(roofing_end_bottom + roofing_decrement, roofing_right_bottom + roofing_decrement, f"{stair_type}[facing={right_dir}]")
            if (i != half_width):
                underroofing_start = underroofing_end_bottom + roofing_decrement
                underroof_type = f"{stair_type}[facing={left_dir},half=top]"
                place_blocks(underroofing_start, underroofing_start+underroofing_dir, underroof_type)
                underroofing_end = underroofing_right_bottom + roofing_decrement
                place_blocks(underroofing_end, underroofing_end + underroofing_dir, underroof_type)

    def construct_roof_walls(self, wood_type, wall_palette, start_bottom, end_bottom, right_bottom, left_bottom, is_north_south, half_width):
        right_wall_start = start_bottom + ([1,0,2] if is_north_south else [2,0,1])
        right_wall_end = (right_bottom + [1,0,-2]) if is_north_south else (left_bottom + [-2,0,1])
        left_wall_start = (left_bottom + [-1,0,2]) if is_north_south else (right_bottom + [2,0,-1])
        left_wall_end = end_bottom + ([-1,0,-2] if is_north_south else [-2,0,-1])

        palettes = [wall_palette, [self.log_type]]
        p = 1
        for i in range(half_width-1):
            vec1 = [0,0,i] if is_north_south else [i,0,0] 
            vec2 = [0,i,i] if is_north_south else [i,i,0]
            vec3 = [0,i,-i] if is_north_south else [-i,i,0]

            place_paletted_blocks(right_wall_start + vec1, right_wall_start + vec2, palettes[p])
            place_paletted_blocks(right_wall_end - vec1, right_wall_end + vec3, palettes[p])
            place_paletted_blocks(left_wall_start + vec1, left_wall_start + vec2, palettes[p])
            place_paletted_blocks(left_wall_end - vec1, left_wall_end + vec3, palettes[p])
            p = (p+1)%2

    def construct_roof_ridge(self, wood_type, start_bottom, end_bottom, width, is_north_south, half_width):
        if (width%2==0):
            slab_type = wood_type + "_slab[type=bottom]"
            planks_type = wood_type + "_planks"
            ridge_start = start_bottom + ([0,half_width-1,half_width] if is_north_south else [half_width,half_width-1,0])
            ridge_end = end_bottom + ([0,half_width-1,-half_width] if is_north_south else [-half_width,half_width-1,0])
            place_blocks(ridge_start, ridge_end, slab_type)
            ridge_start_one_below = np.add(ridge_start, vec.DOWN)
            ridge_end_one_below = np.add(ridge_end, vec.DOWN)
            place_blocks(ridge_start_one_below, ridge_start_one_below, planks_type)
            place_blocks(ridge_end_one_below, ridge_end_one_below, planks_type)

    def buildChimney(self, chimney_palette, half_width, start, end):
        # Chimney
        interior_start = np.add(start, [2,0,2])
        interior_end = np.add(end, [-2,0,-2])
        chimney_x = np.random.randint(0, (interior_end[0] - interior_start[0]) - 1)
        chimney_z = np.random.randint(0, (interior_end[2] - interior_start[2]) - 1)
        chimney_start = np.add(interior_start, [chimney_x,0,chimney_z])
        chimney_height = half_width + np.random.randint(0,5)
        chimney_end = np.add(chimney_start, [0,chimney_height,0])

        place_paletted_blocks(np.add(chimney_start, [1,0,0]), np.add(chimney_end, [1,0,0]), chimney_palette)
        place_paletted_blocks(np.add(chimney_start, [0,0,1]), np.add(chimney_end, [0,0,1]), chimney_palette)
        place_paletted_blocks(np.add(chimney_start, [1,0,2]), np.add(chimney_end, [1,0,2]), chimney_palette)
        place_paletted_blocks(np.add(chimney_start, [2,0,1]), np.add(chimney_end, [2,0,1]), chimney_palette)
        hay_bale_loc = np.add(chimney_end, [1,-1,1])
        place_block(hay_bale_loc, "hay_block")
        fire_loc = np.add(hay_bale_loc, [0,1,0])
        place_block(fire_loc, "campfire")
