from glm import ivec3
from gdpc.editor import Editor
from gdpc.vector_tools import UP
from structures.furniture.random_generators import *
import numpy as np

# Lantern or torch
class Lighting:
    def build(editor: Editor, loc):
        light = random_light()
        editor.placeBlock(loc, light)


# # Lantern only
# class HangingLantern:
#     size = np.array([3,1,3])

#     def build(editor: Editor):
#         light = random_light_colour("lantern[hanging=true]")
#         place_block(loc + + vec.UP + vec.EAST + vec.SOUTH, light)


# class ChainedLantern:
#     size = np.array([3,2,3])

#     def build(editor: Editor):
#         HangingLantern.construct(loc + vec.DOWN)
#         place_block(loc + vec.UP + vec.EAST + vec.SOUTH, "chain")


class Plate:
    def build(editor: Editor, loc):
        plate = random_plate()
        editor.placeBlock(loc, plate)


class PlantPot:
    def build(editor: Editor, loc):
        pot = Block(f"potted_{random_flower()}")
        editor.placeBlock(loc, pot)


# Not part of lighting, because they are in fact sea pickles
# and don't give off light. They just look like (unlit) candles.
class Candles:
    def build(editor: Editor, loc):
        candles = Block("sea_pickle", states={"waterlogged": "false", "pickles": str(np.random.randint(1,4+1))})
        editor.placeBlock(loc, candles)


class Bonsai:
    def build(editor: Editor, loc):
        stem = random_bonsai_stem()
        editor.placeBlock(loc, stem)
        editor.placeBlock(loc + UP, random_leaves())


class ArmourStand:
    playerNames=["Julpo2000", "Bloepii", "Arth666", "Steve", "Tazaria"]
    signNames=["Julpo2000", "Bloepii", "Arthan", "PhobosDeimos", "Tazaria"]
    def build(editor: Editor, loc: ivec3, rotation=None, playerName=None):
        loc = editor.transform.apply(loc)
        armour = ArmourStand.generate_armour(random_metal(), playerName)

        if(rotation==None):
            editor.runCommand(f"summon armor_stand {loc[0]} {loc[1]} {loc[2]} {{{armour}}}")
        else:
            minecraft_rotation = ArmourStand.generate_rotation(rotation)
            rotation_string = f"Rotation:[{minecraft_rotation}f,0f]"
            editor.runCommand(f"summon armor_stand {loc[0]} {loc[1]} {loc[2]} {{{armour},{rotation_string}}}")
        

    def generate_rotation(rotation):
        if(rotation == 0):
            return 180
        if(rotation == 1):
            return 270
        if(rotation == 2):
            return 0
        return 90

    def generate_armour(metal, playerName=None):
        armour = {
            "boots" : "{}",
            "leggings" : "{}",
            "chestplate" : "{}",
            "helmet" : "{}",
        }

        for armour_piece in armour.keys():
            if (np.random.uniform() < 0.7):
                armour[armour_piece] = f"{{id:{metal}_{armour_piece},Count:1}}"

        if(playerName==None):
            return f"ArmorItems:[{armour['boots']},{armour['leggings']},{armour['chestplate']},{armour['helmet']}]"
        else:
            return f"ArmorItems:[{{id:iron_boots,Count:1}},{{id:iron_leggings,Count:1}},{{id:iron_chestplate,Count:1}}, {{id:\"minecraft:player_head\",Count:1b,tag:{{SkullOwner:{playerName}}}}}]"
        

        


# class Ladder:
#     def construct(start, end, log_type):
#         place_blocks(start, [start[0], end[1], start[2]], "ladder[facing=north]")
#         place_blocks(start + vec.SOUTH, [start[0], end[1], start[2] + 1], log_type)
