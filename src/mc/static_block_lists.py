from gdpc.lookup import OVERWORLD_GENERATED_STRUCTURE_BLOCKS, LEAVES, DYE_COLORS, BARKED_LOGS

from lookup_experiment import ARTIFICIAL

TREE_LOGS = BARKED_LOGS

MUSHROOM_BLOCKS = {'minecraft:mushroom_stem', 'minecraft:red_mushroom_block', 'minecraft:brown_mushroom_block'}

TREE_BLOCKS = TREE_LOGS | LEAVES | MUSHROOM_BLOCKS | {'minecraft:bamboo',}

FROZEN_WATER = {'minecraft:ice', 'minecraft:frosted_ice', 'minecraft:blue_ice', 'minecraft:packed_ice'}

WATER_BLOCKS = {'minecraft:water',} | FROZEN_WATER

MANMADE_BLOCKS = ARTIFICIAL

AIR_BLOCKS = {'minecraft:air', 'minecraft:void_air', 'minecraft:cave_air'}

LAVA_BLOCKS = {'minecraft:lava', 'minecraft:magma_block'}

BANNNER_BLOCKS = set([color + "_wall_banner" for color in DYE_COLORS])

RANDOM_SHIT_IN_TREES = {'minecraft:beehive', 'minecraft:cocoa', 'minecraft:moss_carpet'}

