# Vincent Prins, s1935763

import numpy as np
from bed import *
from piano import *
from shelf import *
from table import *
from kitchen import *
from metal_workshop import *
from clock import *
from workbench import *
import vectors as vec

class Interior:
    def __init__(self,start, end, wood_type, log_type, box_height, ladder_start):
        area = (end[0] - start[0]) * (end[2] - start[2])

        all_furniture = [Table(wood_type), Kitchen(), MetalWorkshop(), Clock(wood_type), Workbench(wood_type), Shelf(wood_type), Piano(wood_type), Bed()]
        all_lanterns = [HangingLantern, ChainedLantern]
        n_furniture = int(area/24)
        selected_furniture = np.random.choice(all_furniture, n_furniture, n_furniture > len(all_furniture))
        selected_lanterns = np.random.choice(all_lanterns, n_furniture)
        object_locs = [(vec.LEFT, vec.LEFT)] # Start with only the location of the door.
        if ladder_start is None:
            ladder_start = np.array([start[0], start[1], end[2]]) + vec.BACK * 3 + vec.LEFT * 1
            place_block(start + vec.BACK + vec.LEFT, f"{wood_type}_door[half=lower]")
            place_block(start + vec.BACK + vec.LEFT + vec.UP, f"{wood_type}_door[half=upper]")

        ladder_start = self.build_ladder(start, ladder_start, log_type, object_locs, box_height)
        self.build_objects(start, end, selected_furniture, object_locs, False)
        self.build_objects(start, end, selected_lanterns, object_locs, True)

        self.ladder_start = ladder_start

    def build_ladder(self, start, ladder_start, log_type, object_locs, box_height):
        ladder_end = ladder_start + vec.FORWARD + box_height * vec.UP
        object_locs.append((ladder_start-start, ladder_end-start))
        Ladder.construct(ladder_start, ladder_end, log_type)
        return ladder_start + (box_height+1) * vec.UP

    def build_objects(self, start, end, objects, object_locs, on_ceiling):
        for object in objects:
            max_loc = (end - start) - object.size
            if (max_loc[0] < 0 or max_loc[2] < 0):
                break
            # 10 attempts to place object.
            for i in range(10):
                x = np.random.randint(max_loc[0]+1)
                y = (end - start)[1]-2 if on_ceiling else 0
                z = np.random.randint(max_loc[2]+1)
                loc_start = np.array([x,y,z])
                loc_end = loc_start + object.size - vec.XYZ
                has_overlap = False
                for other_loc in object_locs:
                    if (vec.are_boxes_colliding(loc_start, loc_end, other_loc[0], other_loc[1])):
                        has_overlap = True
                        break
                if (not has_overlap):
                    object_locs.append((loc_start,loc_end))
                    object.construct(start + loc_start)
                    break
