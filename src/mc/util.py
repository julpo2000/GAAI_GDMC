from dataclasses import dataclass
from glm import ivec3


def to_namespaced_id(block_name: str):
    if ":" in block_name:
        return block_name
    return f"minecraft:{block_name}" # This works so long as we're not using mods


def axisVectorToString(vec: ivec3):
    m = {
        (1, 0, 0): "x",
        (0, 1, 0): "y",
        (0, 0, 1): "z",
    }
    v = (
        vec.x != 0,
        vec.y != 0,
        vec.z != 0,
    )
    try:
        return m[v]
    except KeyError as e:
        raise ValueError("axisVectorToString: exactly one vector component must be non-zero") from e


def axisStringToVector(axis: str):
    m = {
        "x": ivec3(1,0,0),
        "y": ivec3(0,1,0),
        "z": ivec3(0,0,1),
    }
    return m[axis]


def facingVectorToString(vec: ivec3):
    m = {
        ( 0, 0,-1): "north",
        ( 0, 0, 1): "south",
        ( 0,-1, 0): "down",
        ( 0, 1, 0): "up",
        (-1, 0, 0): "west",
        ( 1, 0, 0): "east",
    }
    v = (
        -1 if vec[0] < 0 else 1 if vec[0] > 0 else 0,
        -1 if vec[1] < 0 else 1 if vec[1] > 0 else 0,
        -1 if vec[2] < 0 else 1 if vec[2] > 0 else 0,
    )
    try:
        return m[v]
    except KeyError as e:
        raise ValueError("facingVectorToString: exactly one vector component must be non-zero") from e


def facingStringToVector(direction: str):
    m = {
        "north": ivec3( 0, 0,-1),
        "south": ivec3( 0, 0, 1),
        "down":  ivec3( 0,-1, 0),
        "up":    ivec3( 0, 1, 0),
        "west":  ivec3(-1, 0, 0),
        "east":  ivec3( 1, 0, 0),
    }
    return m[direction]


def rotateXZaxisString(axis: str, rotation: int):
    strings = ["x", "z"]
    try:
        return strings[(strings.index(axis) + rotation) % 2]
    except ValueError:
        return axis # y


def rotateXZfacingString(axis: str, rotation: int):
    strings = ["north", "east", "south", "west"]
    try:
        return strings[(strings.index(axis) + rotation) % 4]
    except ValueError:
        return axis # up, down


@dataclass
class ConnectionData:
    north: bool = False
    east:  bool = False
    south: bool = False
    west:  bool = False

    def __str__(self):
        def b2s(b: bool):
            return "true" if b else "false"
        return f"north={b2s(self.north)},east={b2s(self.east)},south={b2s(self.south)},west={b2s(self.west)}"


def rotateXZconnectionData(connection_data: ConnectionData, rotation: int):
    rotated = ConnectionData()
    inverse_rotation = (-rotation + 4) % 4
    rotated.north = getattr(connection_data, rotateXZfacingString("north", inverse_rotation))
    rotated.east  = getattr(connection_data, rotateXZfacingString("east" , inverse_rotation))
    rotated.south = getattr(connection_data, rotateXZfacingString("south", inverse_rotation))
    rotated.west  = getattr(connection_data, rotateXZfacingString("west" , inverse_rotation))
    return rotated
