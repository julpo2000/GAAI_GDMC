from dataclasses import dataclass

from util import isSequence
from vectors import Vec3, rotateXZ
from minecraftUtil import axisStringToVector, axisVectorToString, facingStringToVector, facingVectorToString

@dataclass
class Block:
    name:      str  = "minecraft:stone" # May be a sequence of strings
    axis:      Vec3 = None
    facing:    Vec3 = None
    otherData: str  = None # Perhaps this should have been a dict, or an actual NBT data structure

    def rotate(self, rotation: int):
        if not self.axis   is None: self.axis   = rotateXZ(self.axis,   rotation)
        if not self.facing is None: self.facing = rotateXZ(self.facing, rotation)

    def toString(self, rotation: int = 0):
        """ If [self.name] is a sequence of strings, the corresponding of strings is returned """

        if self.axis is None and self.facing is None and self.otherData is None:
            data = ""
        else:
            dataItems = []
            if not self.axis      is None: dataItems.append("axis="   + axisVectorToString(  rotateXZ(self.axis,   rotation)))
            if not self.facing    is None: dataItems.append("facing=" + facingVectorToString(rotateXZ(self.facing, rotation)))
            if not self.otherData is None: dataItems.append(self.otherData)
            data = "[" + ",".join(dataItems) + "]"

        if not isinstance(self.name, str) and isSequence(self.name):
            return [name + data for name in self.name]
        else:
            return self.name + data

    def __str__(self):
        return self.toString(0)

    # @staticmethod
    # def fromString(string: str, rotation: int = 0):
    #     """
    #     [rotation] specifies the rotation with which we are looking at the block.
    #     That is, its /inverse/ will be added to the returned Block.
    #     """
    #     name, _, data = string.partition("[")
    #     block = Block(name)
    #     if data:
    #         dataItems = data[:-1].split(",")
    #         otherDataItems = []
    #         for dataItem in dataItems:
    #             key, _, value = dataItem.partition("=")
    #             if key == "axis":
    #                 block.axis = axisStringToVector(value)
    #             elif key == "facing":
    #                 block.facing = facingStringToVector(value)
    #             else:
    #                 otherDataItems += dataItem
    #         block.otherData = ",".join(otherDataItems)

    @staticmethod
    def fromBlockCompound(blockCompound, rotation: int = 0):
        """
        [rotation] specifies the rotation with which we are looking at the block.
        That is, its /inverse/ will be added to the returned Block.
        """
        block = Block(str(blockCompound["Name"]))
        if "Properties" in blockCompound:
            properties = blockCompound["Properties"]
            dataItems = []
            for key in properties:
                value = str(properties[key])
                if key == "axis":
                    block.axis = axisStringToVector(value)
                elif key == "facing":
                    block.facing = facingStringToVector(value)
                # elif key == "shape":
                #     pass # Drop this key
                else:
                    dataItems.append(str(key) + "=" + value)
            if dataItems:
                block.otherData = ",".join(dataItems)

        inverseRotation = (-rotation + 4) % 4
        block.rotate(inverseRotation)

        return block
