from vectors import Vec3, vec3


def axisVectorToString(vec: Vec3):
    m = {
        (1, 0, 0):  "x",
        (0, 1, 0):  "y",
        (0, 0, 1):  "z",
    }

    v = (
        0 if vec[0] == 0 else 1,
        0 if vec[1] == 0 else 1,
        0 if vec[2] == 0 else 1,
    )

    return m[v]


def axisStringToVector(axis: str):
    m = {
        "x": vec3(1, 0, 0),
        "y": vec3(0, 1, 0),
        "z": vec3(0, 0, 1),
    }

    return m[axis]


def facingVectorToString(vec: Vec3):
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

    return m[v]


def facingStringToVector(direction: str):
    m = {
        "north":  vec3( 0, 0,-1),
        "south":  vec3( 0, 0, 1),
        "down": vec3( 0,-1, 0),
        "up":    vec3( 0, 1, 0),
        "west":   vec3(-1, 0, 0),
        "east":   vec3( 1, 0, 0),
    }

    return m[direction]
