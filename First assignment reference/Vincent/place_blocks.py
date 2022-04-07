# Modified by: Vincent Prins, s1935763

import interfaceUtils
import vectors as vec
import numpy as np

# Do we send blocks in batches to speed up the generation process?
USE_BATCHING = True


def setBlock(x, y, z, block):
    """Place blocks or add them to batch."""
    if USE_BATCHING:
        # add block to buffer, send once buffer has 100 items in it
        interfaceUtils.placeBlockBatched(x, y, z, block, 100)
    else:
        interfaceUtils.setBlock(x, y, z, block)


# Readies for an inclusive range()
def get_block_iterators(a,b):
    # Always iterate from smallest to largest number
    if (a > b):
        temp = a
        a = b
        b = temp
    # Add inclusivity
    return a, b+1


def place_block(loc, block_type):
    place_blocks(loc, loc, block_type)


def place_blocks(start, end, block_type):
    place_paletted_blocks(start, end, [block_type])


def place_paletted_blocks(start, end, palette):
    x1, y1, z1 = start
    x2, y2, z2 = end
    x1, x2 = get_block_iterators(x1, x2)
    y1, y2 = get_block_iterators(y1, y2)
    z1, z2 = get_block_iterators(z1, z2)

    for x in range(x1, x2):
        for y in range(y1, y2):
            for z in range(z1, z2):
                rand_i = np.random.randint(0,len(palette))
                blocktype = palette[rand_i]
                setBlock(x, y, z, blocktype)


def placeCheckeredBlocks(start, end, palette):
    x1, y1, z1 = start
    x2, y2, z2 = end
    x1, x2 = get_block_iterators(x1, x2)
    y1, y2 = get_block_iterators(y1, y2)
    z1, z2 = get_block_iterators(z1, z2)

    i = 0
    for x in range(x1, x2):
        i = (i + 1) % 2
        j = i
        for y in range(y1, y2):
            j = (j + 1) % 2
            k = j
            for z in range(z1, z2):
                k = (k + 1) % 2
                blocktype = palette[k]
                setBlock(x, y, z, blocktype)

def place_paletted_hollow_box(start, end, palette):
    place_paletted_blocks(start, (start[0], end[1], end[2]), palette)
    place_paletted_blocks(start, (end[0], end[1], start[2]), palette)
    place_paletted_blocks(end, (end[0], start[1], start[2]), palette)
    place_paletted_blocks(end, (start[0], start[1], end[2]), palette)
    # Fill with air
    place_blocks(start + vec.XZ, end - vec.XYZ, "air")
