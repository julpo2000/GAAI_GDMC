from agents.world import World
from gdpc.block import Block
import numpy as np
from typing import List
from structures.container_item.container_item_factory import *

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


def random_flower(potted=False):
    flowers = ["cornflower", "oxeye_daisy", "poppy", "dandelion", "allium", "pink_tulip", "white_tulip", "orange_tulip", "red_tulip"]
    if potted:
        return Block("potted_" + np.random.choice(flowers))
    else:
        return Block(np.random.choice(flowers))


def random_leaves():
    leaves = ["oak", "dark_oak", "acacia", "jungle"]
    return Block(f"{np.random.choice(leaves)}_leaves", states={"persistent": "true"})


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
        return Block("water_cauldron", states={"level": str(np.random.randint(1, 4))})

def random_chest(generator: ContainerItemFactory = GenericItemFactory()):
    return random_container(generator)

def random_container(generator: ContainerItemFactory = GenericItemFactory(), container="chest"):
    items = []
    for _ in range(12):
        id = generator.generate()
        slot = random.randint(0,26)
        count = random.randint(1,16)
        other_data = None
        if id == "written_book":
            other_data = f"tag:{World.chronicle}"
        item = container_item_format(id, slot, count, other_data)
        items.append(item)
    container = Block(container)
    return container_with_items(container, items)

def container_item_format(id, slot, count, other_data=None) -> str:
    required_data = f'Slot:{slot},id:{id},Count:{count}'
    if other_data:
        full_data = ','.join([required_data,other_data])
    else:
        full_data = required_data

    return f"{{{full_data}}}"

def container_with_items(container: Block, items: List[str]) -> Block:
    container.data = "{" + f"Items:[{','.join(items)}]" + "}"
    return container

def random_commerce_item_generator(k=1):
    generators = {
        LeatherworkerItemFactory: 1,
        FarmerItemFactory: 1,
        ToolItemFactory: 1,
        ArmoryItemFactory: 1,
        FletcherItemFactory: 1,
        FurnitureItemFactory: 1,
        FlowerItemFactory: 1,
        WoolItemFactory: 1,
        BeekeeperItemFactory: 1,
        MinerItemFactory: 1,
        WoodcutterItemFactory: 1,
        MeatItemFactory: 1,
        FishItemFactory: 1,
        VegetableItemFactory: 1,
    }
    chosen = random.choices(list(set(list(generators.keys()))), list(generators.values()), k=k)
    if k == 1:
        return chosen[0]
    else:
        return chosen

        
def random_workbench_utensil(generator: ContainerItemFactory = GenericItemFactory()):
    utensils = ["crafting_table", "fletching_table", "loom"]
    if np.random.uniform() < 0.3:
        return Block(np.random.choice(utensils))
    else:
        containers = ["barrel", "chest"]
        return random_container(generator, container=np.random.choice(containers))
