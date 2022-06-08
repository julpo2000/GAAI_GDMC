from glm import ivec2, ivec3
from mc.interface import Interface
from mc.vectorUtil import Rect, Transform, addY
from mc.block import Block
from agents.plot import Plot
from agents.world import World
from structures.furniture.small_objects import ArmourStand
from structures.util import bottomToRoadCenterTransform
from mc.geometry import placeRect
from mc.nbt_util import sign_nbt

playerNames=["Julpo2000", "Bloepii", "Arth666", "PhobosDeimos", "Julpo2000"]
signNames=["Julpo2000", "Bloepii", "Arthan", "PhobosDeimos", "Julpo2000"]
CREATORS_STATUE_SIZE = ivec2(len(playerNames)*2+1, 3)

class creatorsStatue:
    def build(self, itf : Interface, world: World, plot: Plot):
        transform = Transform(addY(plot.rect.offset, plot.height - 1))
        itf.transform.push(transform)

        # place stone at ground level
        placeRect(itf, Rect(size=ivec2(plot.rect.size.x, plot.rect.size.y)), 0, Block("stone_bricks"))

        # clear area above the stone
        height = 3
        for y in range(1, height):
            placeRect(itf, Rect(size=ivec2(plot.rect.size.x, plot.rect.size.y)), y, Block("air"))
        
        # place blocks for the armor stands to be placed on and place armor stands

        starting_spot = ivec3(1, 0, 1) 
        for i in range(len(playerNames)):
            itf.placeBlock(starting_spot+ivec3(2*i, 1, 0), Block("polished_andesite"))
            itf.placeBlock(starting_spot+ivec3(2*i, 1, -1), Block("oak_wall_sign", facing="north", nbt=sign_nbt(line2=signNames[i])))
            armour_stand_loc = starting_spot+ivec3(2*i, 2, 0)
            ArmourStand.build(itf,armour_stand_loc, rotation=transform.rotation, playerName=playerNames[i])
        itf.transform.pop(transform)
