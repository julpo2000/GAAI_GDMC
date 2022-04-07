import random
import interfaceUtils
import mapUtils
from WorldPosition import WorldPosition, WorldVolume
import numpy as np
import math
from interfaceUtils import runCommand


class Room:
    def __init__(self, volumes, wood_types):
        self.volumes = volumes
        self.furniture_wood = random.choice(wood_types)

        self.potted_flowers = ["flower_pot", "potted_dandelion", "potted_poppy", "potted_blue_orchid", "potted_allium",
                               "potted_azure_bluet", "potted_red_tulip", "potted_orange_tulip", "potted_white_tulip",
                               "potted_pink_tulip", "potted_oxeye_daisy", "potted_cornflower", "potted_lily_of_the_valley",
                               "potted_wither_rose", "potted_oak_sapling", "potted_spruce_sapling", "potted_birch_sapling",
                               "potted_jungle_sapling", "potted_acacia_sapling", "potted_dark_oak_sapling", "potted_red_mushroom",
                               "potted_brown_mushroom", "potted_fern", "potted_dead_bush", "potted_cactus", "potted_bamboo",
                               "potted_azalea_bush", "potted_flowering_azalea_bush", "potted_crimson_fungus", "potted_warped_fungus",
                               "potted_crimson_roots", "potted_warped_roots"]

        self.colors = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray",
                       "cyan", "purple", "blue", "brown", "green", "red", "black"]

        self.select_room_types()

    def select_room_types(self):
        possible_choices = [self.sit_corner, self.kitchen_corner, self.enchanting_corner, self.smith_corner,
                            self.chest_corner, self.music_corner, self.crafting_corner, self.lounge_corner,
                            self.empty_corner]
        room_types = [self.sleep_corner] + random.sample(possible_choices, 3)
        random.shuffle(room_types)

        for i, room in enumerate(self.volumes):
            room.rotate(i if i % 2 is 0 else i + 2)
            room_types[i](room, i)
            # self.kitchen_corner(room, i)

    def sit_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        flower = bool(random.getrandbits(1))

        for x in range(volume.x_length):
            volume.set_block_type(x, 0, 0, self.furniture_wood + "stairs[half=bottom, facing=" + facing[i] + "]")

        for z in range(volume.z_length):
            volume.set_block_type(0, 0, z, self.furniture_wood + "stairs[half=bottom, facing=" + facing[(i - 1) % 4] + "]")

        volume.set_block_type(2, 0, 2, self.furniture_wood + "fence]")
        volume.set_block_type(2, 1, 2, self.furniture_wood + "pressure_plate]")
        if flower:
            volume.set_block_type(0, 0, 0, self.furniture_wood + "planks]")
            volume.set_block_type(0, 1, 0, random.choice(self.potted_flowers))

    def sleep_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        color = random.choice(self.colors)
        nightstand = bool(random.getrandbits(1))
        flower = bool(random.getrandbits(1))

        volume.set_block_type(0, 0, 0, color + "_bed[part=head, facing=" + facing[(i - 1) % 4] + "]")
        volume.set_block_type(1, 0, 0, color + "_bed[part=foot, facing=" + facing[(i - 1) % 4] + "]")

        if nightstand:
            volume.set_block_type(0, 0, 1, self.furniture_wood + "planks]")
            if flower:
                volume.set_block_type(0, 1, 1, random.choice(self.potted_flowers))
            else:
                volume.set_block_type(0, 1, 1, "lantern")

    def kitchen_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}


        lever = bool(random.getrandbits(1))
        brewing_stand = bool(random.getrandbits(1))

        volume.set_block_type(0, 0, 0, self.furniture_wood + "planks")
        volume.set_block_type(1, 0, 0, "smoker[facing=" + facing[(i + 2) % 4] + "]")
        volume.set_block_type(2, 0, 0, "furnace[facing=" + facing[(i + 2) % 4] + "]")

        volume.set_block_type(0, 0, 1, self.furniture_wood + "slab[type=top]")
        volume.set_block_type(0, 0, 2, self.furniture_wood + "planks")

        if lever:
            volume.set_block_type(0, 1, 0, "lever[face=floor, facing=" + facing[(i - 1) % 4] + "]")
        else:
            volume.set_block_type(0, 1, 0, "lantern")

        if brewing_stand:
            volume.set_block_type(0, 1, 2, "brewing_stand")

    def enchanting_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        brewing_stand = bool(random.getrandbits(1))
        end_rod = bool(random.getrandbits(1))
        soul_lantern = bool(random.getrandbits(1))

        volume.set_block_type(0, 0, 0, "bookshelf")
        volume.set_block_type(0, 1, 0, "bookshelf")
        if bool(random.getrandbits(1)):
            volume.set_block_type(0, 2, 0, "bookshelf")

        volume.set_block_type(1, 0, 0, "bookshelf")
        if bool(random.getrandbits(1)):
            volume.set_block_type(1, 1, 0, "bookshelf")

        volume.set_block_type(2, 0, 0, "bookshelf")
        if end_rod:
            volume.set_block_type(2, 1, 0, "end_rod")

        volume.set_block_type(0, 0, 1, "bookshelf")
        volume.set_block_type(0, 1, 1, "bookshelf")
        if soul_lantern:
            volume.set_block_type(0, 2, 1, "soul_lantern")

        volume.set_block_type(0, 0, 2, "bookshelf")
        if brewing_stand:
            volume.set_block_type(0, 1, 2, "brewing_stand")

        volume.set_block_type(2, 0, 2, "enchanting_table")

    def smith_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        anvil = random.choice(["anvil", "chipped_anvil", "damaged_anvil"])

        volume.set_block_type(0, 0, 0, "stone_bricks")
        volume.set_block_type(1, 0, 0, "stone_bricks")
        volume.set_block_type(2, 0, 0, anvil + "[facing=" + facing[(i + 1) % 4] + "]")

        volume.set_block_type(0, 0, 1, "blast_furnace[facing=" + facing[(i + 1) % 4] + "]")
        volume.set_block_type(0, 0, 2, "blast_furnace[facing=" + facing[(i + 1) % 4] + "]")

    def chest_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        flower = bool(random.getrandbits(1))

        volume.set_block_type(0, 0, 0, self.furniture_wood + "planks")
        volume.set_block_type(1, 0, 0, "chest[type=right, facing=" + facing[(i + 2) % 4] + "]")
        volume.set_block_type(2, 0, 0, "chest[type=left, facing=" + facing[(i + 2) % 4] + "]")

        volume.set_block_type(0, 0, 1, "chest[type=left, facing=" + facing[(i + 1) % 4] + "]")
        volume.set_block_type(0, 0, 2, "chest[type=right, facing=" + facing[(i + 1) % 4] + "]")

        if flower:
            volume.set_block_type(0, 1, 0, random.choice(self.potted_flowers))
        else:
            volume.set_block_type(0, 1, 0, "lantern")

    def music_corner(self, volume, i):
        color = random.choice(self.colors)

        for x in range(volume.x_length):
            for z in range(volume.z_length):
                volume.set_block_type(x, 0, z, color + "_carpet")

        volume.set_block_type(0, 0, 0, "jukebox")

    def crafting_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        lantern = bool(random.getrandbits(1))

        volume.set_block_type(0, 0, 0, self.furniture_wood + "planks")
        volume.set_block_type(1, 0, 0, self.furniture_wood + "slab[type=top]")
        volume.set_block_type(2, 0, 0, "crafting_table")

        volume.set_block_type(0, 0, 1, self.furniture_wood + "slab[type=top]")
        volume.set_block_type(0, 0, 2, self.furniture_wood + "stairs[half=bottom, facing=" + facing[i] + "]")

        if lantern:
            volume.set_block_type(0, 1, 0, "lantern")

    def lounge_corner(self, volume, i):
        facing = {0: "north", 1: "east", 2: "south", 3: "west"}

        volume.set_block_type(0, 0, 0, self.furniture_wood + "wall_sign[facing=" + facing[(i - 1) % 4] + "]")
        volume.set_block_type(1, 0, 0, self.furniture_wood + "stairs[half=bottom, facing= " + facing[i] + "]")
        volume.set_block_type(2, 0, 0, self.furniture_wood + "wall_sign[facing=" + facing[(i + 1) % 4] + "]")

        volume.set_block_type(1, 0, 1, self.furniture_wood + "slab[type=bottom]")

    def empty_corner(self, volume, i):
        pass





