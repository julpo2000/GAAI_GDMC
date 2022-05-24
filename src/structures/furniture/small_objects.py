# Vincent Prins, s1935763

from glm import ivec3
from mc.interface import Interface, run_command
from mc.vectorUtil import UP
from structures.furniture.random_generators import *
import numpy as np

# Lantern or torch
class Lighting:
    def build(itf: Interface, loc):
        light = random_light()
        itf.placeBlock(loc, light)


# # Lantern only
# class HangingLantern:
#     size = np.array([3,1,3])

#     def build(itf: Interface):
#         light = random_light_colour("lantern[hanging=true]")
#         place_block(loc + + vec.UP + vec.LEFT + vec.FORWARD, light)


# class ChainedLantern:
#     size = np.array([3,2,3])

#     def build(itf: Interface):
#         HangingLantern.construct(loc + vec.DOWN)
#         place_block(loc + vec.UP + vec.LEFT + vec.FORWARD, "chain")


class Plate:
    def build(itf: Interface, loc):
        plate = random_plate()
        itf.placeBlock(loc, plate)


class PlantPot:
    def build(itf: Interface, loc):
        pot = Block(f"potted_{random_flower()}")
        itf.placeBlock(loc, pot)


# Not part of lighting, because they are in fact sea pickles
# and don't give off light. They just look like (unlit) candles.
class Candles:
    def build(itf: Interface, loc):
        candles = Block(f"sea_pickle[waterlogged=false,pickles={np.random.randint(1,4+1)}]")
        itf.placeBlock(loc, candles) 


class Bonsai:
    def build(itf: Interface, loc):
        stem = random_bonsai_stem()
        itf.placeBlock(loc, stem)
        itf.placeBlock(loc + UP, random_leaves())

        
class ArmourStand:
    def build(itf: Interface, loc):
        loc = itf.transform.apply(loc)
        armour = ArmourStand.generate_armour(random_metal())
        run_command(f"summon armor_stand {loc[0]} {loc[1]} {loc[2]} {armour}")

    def generate_armour(metal):
        armour = {
            "boots" : "{}",
            "leggings" : "{}",
            "chestplate" : "{}",
            "helmet" : "{}",
        }

        for armour_piece in armour.keys():
            if (np.random.uniform() < 0.7):
                armour[armour_piece] = f"{{id:{metal}_{armour_piece},Count:1}}"

        return f"{{ArmorItems:[{armour['boots']},{armour['leggings']},{armour['chestplate']},{armour['helmet']}]}}"


# class Ladder:
#     def construct(start, end, log_type):
#         place_blocks(start, [start[0], end[1], start[2]], "ladder[facing=north]")
#         place_blocks(start + vec.FORWARD, [start[0], end[1], start[2] + 1], log_type)
