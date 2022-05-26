# Vincent Prins, s1935763

from mc.block import Block
import numpy as np

# # Creates palette of n colours.
# def random_colour_palette(n):
#     palette = ["magenta", "orange", "white", "black", "red", "green","yellow","lime","cyan","blue","pink"]
#     return np.random.choice(palette, n, replace=False)


# # Creates palette of between 2 and 4 gray stone types.
# def random_stone_palette():
#     palette = ["cobblestone", "stone_bricks", "andesite", "stone", "polished_andesite"]
#     return np.random.choice(palette, np.random.randint(2,4+1), replace=False)


# # Creates palette of between 1 and 3 white blocks.
# def random_tudor_palette():
#     palette = ["snow_block", "smooth_quartz", "diorite", "white_concrete", "white_wool", "polished_diorite"]
#     return np.random.choice(palette, np.random.randint(1,3+1), replace=False)


def random_wood_type():
    woods = ["oak", "dark_oak", "spruce", "birch", "acacia", "jungle"]
    return np.random.choice(woods)


# def random_log_type(wood):
#     if (wood == "warped"):
#         # Unstripped warped looks ugly.
#         return "stripped_warped_stem"
#     else:
#         log = wood + "_log"
#         # Unstripped birch looks ugly.
#         if (np.random.uniform() < 0.5 or wood == "birch"):
#             log = "stripped_" + log
#         return log


def random_flower():
    flowers = ["cornflower", "oxeye_daisy", "poppy", "dandelion", "allium", "pink_tulip", "white_tulip", "orange_tulip", "red_tulip"]
    return Block(np.random.choice(flowers))


def random_leaves():
    leaves = ["oak", "dark_oak", "acacia", "jungle"]
    return Block(f"{np.random.choice(leaves)}_leaves[persistent=true]")


def random_plate():
    plates = ["stone", "polished_blackstone", "light_weighted", "heavy_weighted"]
    return Block(f"{np.random.choice(plates)}_pressure_plate")


def random_light():
    lights = ["lantern", "torch"]
    light = np.random.choice(lights)
    return Block(random_light_colour(light))


# Yellow or blue
def random_light_colour(light):
    if (np.random.uniform() < 0.5):
        return f"soul_{light}"
    else:
        return light


def random_bonsai_stem():
    stems = ["bamboo", "dead_bush"]
    return Block(f"potted_{np.random.choice(stems)}")


def random_metal():
    metals = ["diamond", "iron", "golden", "chainmail", "netherite"]
    return np.random.choice(metals)


def random_furnace_lit_status(furnace: Block):
    dir = "east" if np.random.uniform() < 0.5 else "west"
    furnace.facing = dir
    lit = "true" if np.random.uniform() < 0.5 else "false"
    furnace.otherData = f"lit={lit}"
    return furnace

def random_kitchen_utensil():
    if (np.random.uniform() < 0.75):
        furnaces = ["furnace", "smoker", "blast_furnace"]
        block = Block(np.random.choice(furnaces))
        return random_furnace_lit_status(block)
    else:
        return Block(f"cauldron[level={np.random.randint(4)}]")
        
def random_workbench_utensil():
    utensils = ["crafting_table", "chest", "fletching_table", "barrel", "loom"]
    return Block(np.random.choice(utensils))
