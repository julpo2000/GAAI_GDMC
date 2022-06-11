import numpy as np
import random

class ContainerItemFactory:
    items: dict

    @classmethod
    def generate(cls) -> str:
        return random.choices(list(cls.items.keys()), list(cls.items.values()))[0]

class GenericItemFactory(ContainerItemFactory):
    items = {
        "written_book" : 2,
        "stick" : 1,
        "cobblestone" : 1,
        "arrow" : 1,
        "oak_log" : 1,
        "bread" : 1,
        "flint" : 1,
        "coal" : 1,
        "iron_ingot" : 1,
        "dirt" : 1,
        "white_wool" : 1,
        "glass" : 1,
        "torch" : 1,
    }


class LeatherworkerItemFactory(ContainerItemFactory):
    items = {
        "leather" : 4,
        "rabbit_hide" : 4,
        "cauldron" : 1,
        "leather_chestplate" : 1,
        "leather_helmet" : 1,
        "leather_boots" : 1,
        "leather_leggings" : 1,
        "leather_horse_armor" : 1,
        "raw_beef" : 1,
        "saddle" : 1,
    }

class VegetableItemFactory(ContainerItemFactory):
    items = {
        "apple" : 1,
        "carrot" : 1,
        "potato" : 1,
        "bread" : 1,
        "beetroot" : 1,
        "sweet_berries" : 1,
        "pumpkin_pie" : 1,
        "melon_slice" : 1,
        "pumpkin" : 1,
    }

class FishItemFactory(ContainerItemFactory):
    items = {
        "cod" : 1,
        "cooked_cod" : 1,
        "fishing_rod" : 1,
        "string" : 1,
        "flint" : 1,
        "salmon" : 1,
        "cooked_salmon" : 1,
        "tropical_fish" : 1,
        "tropical_fish_bucket" : 1,
        "salmon_bucket" : 1,
        "cod_bucket" : 1,
        "water_bucket" : 1,
    }

class MeatItemFactory(ContainerItemFactory):
    items = {
        "porkchop" : 1,
        "cooked_porkchop" : 1,
        "mutton" : 1,
        "cooked_mutton" : 1,
        "chicken" : 1,
        "cooked_chicken" : 1,
        "beef" : 1,
        "cooked_beef" : 1,
        "rabbit" : 1,
        "cooked_rabbit" : 1,
    }

class WoodcutterItemFactory(ContainerItemFactory):
    items = {
        "iron_axe" : 4,
        "diamond_axe" : 4,
        "oak_sapling" : 1,
        "oak_log" : 1,
        "spruce_sapling" : 1,
        "spruce_log" : 1,
        "acacia_sapling" : 1,
        "acacia_log" : 1,
        "jungle_sapling" : 1,
        "jungle_log" : 1,
        "birch_sapling" : 1,
        "birch_log" : 1,
        "dark_oak_sapling" : 1,
        "dark_oak_log" : 1,
    }

class MinerItemFactory(ContainerItemFactory):
    items = {
        "iron_pickaxe" : 4,
        "diamond_pickaxe" : 4,
        "coal" : 1,
        "charcoal" : 1,
        "diamond" : 1,
        "diamond_ore" : 1,
        "iron" : 1,
        "iron_ore" : 1,
        "gold" : 1,
        "gold_ore" : 1,
        "torch" : 1,
        "lantern" : 1,
        "cobblestone" : 3,
    }

class BeekeeperItemFactory(ContainerItemFactory):
    items = {
        "bee_nest" : 1,
        "bee_hive" : 1,
        "honey_block" : 1,
        "honey_bottle" : 1,
        "honeycomb_block" : 1,
        "honeycomb" : 1,
    }

class WoolItemFactory(ContainerItemFactory):
    items = {
        "shears" : 4,
        "string" : 1,
        "loom" : 2,
        "white_wool" : 1,
        "red_wool" : 1,
        "green_wool" : 1,
        "yellow_wool" : 1,
        "blue_wool" : 1,
        "blue_dye" : 1,
        "red_dye" : 1,
        "green_dye" : 1,
        "mutton" : 1,
    }

class FlowerItemFactory(ContainerItemFactory):
    items = {
        "poppy" : 1,
        "dandelion" : 1,
        "allium" : 1,
        "blue_orchid" : 1,
        "cornflower" : 1,
        "lilac" : 1,
        "rose_bush" : 1,
    }

class FurnitureItemFactory(ContainerItemFactory):
    items = {
        "crafting_table" : 1,
        "loom" : 1,
        "stonecutter" : 1,
        "smoker" : 1,
        "furnace" : 1,
        "blast_furnace" : 1,
        "cartography_table" : 1,
        "fletching_table" : 1,
        "grind_stone" : 1,
        "lectern" : 1,
        "bookshelf" : 1,
        "smithing_table" : 1,
    }

class FletcherItemFactory(ContainerItemFactory):
    items = {
        "arrow": 3,
        "crossbow": 2,
        "bow": 2,
        "stick": 1,
        "feather": 1,
        "flint": 1,
        "fletching_table" : 1,
    }

class ArmoryItemFactory(ContainerItemFactory):
    items = {
        "smithing_table": 4,
        "shield": 4,
        "iron_helmet" : 1, 
        "iron_chestplate" : 1, 
        "iron_leggings" : 1, 
        "iron_boots" : 1, 
        "chainmail_helmet" : 1, 
        "chainmail_chestplate" : 1, 
        "chainmail_leggings" : 1, 
        "chainmail_boots" : 1, 
        "diamond_helmet" : 1, 
        "diamond_chestplate" : 1, 
        "diamond_leggings" : 1, 
        "diamond_boots" : 1, 
    }

class ToolItemFactory(ContainerItemFactory):
    items = {
        "grind_stone": 5,
        "iron_sword" : 1, 
        "iron_shovel" : 1, 
        "iron_axe" : 1, 
        "iron_pickaxe" : 1, 
        "diamond_sword" : 1, 
        "diamond_shovel" : 1, 
        "diamond_axe" : 1, 
        "diamond_pickaxe" : 1, 
    }

class FarmerItemFactory(ContainerItemFactory):
    items = {
        "wheat_seeds": 2,
        "wheat": 1,
        "pumpkin_seeds": 2,
        "melon_seeds": 2,
        "beetroot_seeds": 2,
        "water_bucket": 2,
        "iron_hoe" : 1,
        "diamond_hoe" : 1,
    }
