# Vincent Prins, s1935763

import math
import numpy as np

UP = np.array([0,1,0])
DOWN = np.array([0,-1,0])
LEFT = np.array([1,0,0])
RIGHT = np.array([-1,0,0])
FORWARD = np.array([0,0,1])
BACK = np.array([0,0,-1])
XYZ = np.array([1,1,1])
XZ = np.array([1,0,1])

# https://gamedev.stackexchange.com/a/23792
def are_boxes_colliding(a_start, a_end, b_start, b_end):
    if (a_start[0] > b_end[0]): return False
    if (a_end[0] < b_start[0]): return False
    if (a_start[1] > b_end[1]): return False
    if (a_end[1] < b_start[1]): return False
    if (a_start[2] > b_end[2]): return False
    if (a_end[2] < b_start[2]): return False
    return True

def are_boxes_colliding2D(a_start, a_end, b_start, b_end):
    if (a_start[0] > b_end[0]): return False
    if (a_end[0] < b_start[0]): return False
    if (a_start[1] > b_end[1]): return False
    if (a_end[1] < b_start[1]): return False
    return True

def distance2D(a,b):
    return math.sqrt(np.sum((a-b)**2))

