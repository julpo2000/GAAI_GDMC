from gdpc.lookup import OVERWORLD_GENERATED_STRUCTURE_BLOCKS, LEAVES, DYE_COLORS


TREE_LOGS = {'minecraft:acacia_log', 'minecraft:birch_log',
             'minecraft:dark_oak_log', 'minecraft:jungle_log',
             'minecraft:oak_log', 'minecraft:spruce_log'}

MUSHROOM_BLOCKS = {'minecraft:mushroom_stem', 'minecraft:red_mushroom_block', 'minecraft:brown_mushroom_block'}

TREE_BLOCKS = TREE_LOGS | LEAVES | MUSHROOM_BLOCKS | {'minecraft:bamboo',}

FROZEN_WATER = {'minecraft:ice', 'minecraft:frosted_ice', 'minecraft:blue_ice', 'minecraft:packed_ice'}

WATER_BLOCKS = {'minecraft:water',} | FROZEN_WATER

MANMADE_BLOCKS = {'minecraft:birch_planks', 'minecraft:jungle_planks',
                  'minecraft:oak_planks', 'minecraft:acacia_planks',
                  'minecraft:dark_oak_planks', 'minecraft:spruce_planks',
                  'minecraft:crimson_planks', 'minecraft:warped_planks',
                  'minecraft:cut_sandstone', 'minecraft:smooth_sandstone',
                  'minecraft:hay_block', 'minecraft:farmland'} | OVERWORLD_GENERATED_STRUCTURE_BLOCKS

AIR_BLOCKS = {'minecraft:air', 'minecraft:void_air', 'minecraft:cave_air'}

LAVA_BLOCKS = {'minecraft:lava', 'minecraft:magma_block'}

BANNNER_BLOCKS = set([color + "_wall_banner" for color in DYE_COLORS])

RANDOM_SHIT_IN_TREES = {'minecraft:beehive', 'minecraft:cocoa'}

