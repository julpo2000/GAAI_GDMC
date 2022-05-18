from typing import Any, Union, Optional, List
from dataclasses import dataclass

from .util import ConnectionData, rotateXZaxisString, rotateXZfacingString, rotateXZconnectionData


@dataclass
class Block:
    name:        Union[str, List[str]]    = "minecraft:stone"
    axis:        Optional[str]            = None
    facing:      Optional[str]            = None
    connections: Optional[ConnectionData] = None
    otherData:   Optional[str]            = None # Perhaps this should be a dict


    def rotate(self, rotation: int):
        if not self.axis        is None: self.axis        = rotateXZaxisString    (self.axis,        rotation)
        if not self.facing      is None: self.facing      = rotateXZfacingString  (self.facing,      rotation)
        if not self.connections is None: self.connections = rotateXZconnectionData(self.connections, rotation)


    def toString(self, rotation: int = 0):
        """
        Returns a string that identifies the block for the GDMC interface.
        If [self.name] is a list of strings, a corresponding list of strings is returned.
        """

        if self.axis is None and self.facing is None and self.otherData is None:
            data = ""
        else:
            dataItems = []
            if not self.axis        is None: dataItems.append("axis="   + rotateXZaxisString  (self.axis,   rotation))
            if not self.facing      is None: dataItems.append("facing=" + rotateXZfacingString(self.facing, rotation))
            # if not self.connections is None: dataItems.append(str(rotateXZconnectionData(self.connections, rotation)))
            if not self.otherData   is None: dataItems.append(self.otherData)
            data = "[" + ",".join(dataItems) + "]"

        if isinstance(self.name, list):
            return [name + data for name in self.name]
        return self.name + data


    @property
    def needs_late_placement(self):
        return self.connections is not None


    def __str__(self):
        return self.toString(0)


    def __repr__(self):
        # The default repr includes unnecessary default values, which make model dumps way larger
        # than they need to be.
        def optFieldStr(name: str, value: Optional[Any]):
            return ("" if value is None else f",{name}={repr(value)}")
        return (
            f"Block(\"{self.name}\"" +
            optFieldStr("axis",        self.axis)        +
            optFieldStr("facing",      self.facing)      +
            optFieldStr("connections", self.connections) +
            optFieldStr("otherData",   self.otherData)   +
            ")"
        )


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
                if   key == "axis":
                    block.axis = value
                elif key == "facing":
                    block.facing = value
                elif key == "north":
                    if block.connections is None: block.connections = ConnectionData()
                    block.connections.north = (value == "true")
                elif key == "east":
                    if block.connections is None: block.connections = ConnectionData()
                    block.connections.east  = (value == "true")
                elif key == "south":
                    if block.connections is None: block.connections = ConnectionData()
                    block.connections.south = (value == "true")
                elif key == "west":
                    if block.connections is None: block.connections = ConnectionData()
                    block.connections.west  = (value == "true")
                else:
                    dataItems.append(str(key) + "=" + value)
            if dataItems:
                block.otherData = ",".join(dataItems)

        inverseRotation = (-rotation + 4) % 4
        block.rotate(inverseRotation)

        return block
