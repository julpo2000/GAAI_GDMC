from dataclasses import dataclass, field
import numpy as np


Vec2 = np.ndarray
Vec3 = np.ndarray


def vec2(x: int = 0, y: int = 0):
    return np.array([x, y], dtype=np.intc)


def vec3(x: int = 0, y: int = 0, z: int = 0):
    return np.array([x, y, z], dtype=np.intc)


def vec3_with(vec: Vec3, x=None, y=None, z=None):
    return vec3(
        vec[0] if x is None else x,
        vec[1] if y is None else y,
        vec[2] if z is None else z,
    )


def dropY(vec: Vec3):
    return vec2(vec[0], vec[2])


def addY(vec: Vec2, y: int = 0):
    return vec3(vec[0], y, vec[1])


def perpendicular_vec2(vec: Vec2):
    return vec2(vec[1], -vec[0])


def rotateXZ(vec: Vec3, n: int):
    n %= 4
    if n == 0:
        return vec
    if n == 1:
        return vec3(-vec[2], vec[1], vec[0])
    if n == 2:
        return vec3(-vec[0], vec[1], -vec[2])
    if n == 3:
        return vec3(vec[2], vec[1], -vec[0])
    return None


@dataclass
class Transform:
    translation: Vec3 = vec3(0, 0, 0)
    rotation:    int  = 0 # XZ-rotation; 0, 1, 2 or 3; specifically intended for Minecraft

    def mul(self, v: Vec3):
        return rotateXZ(v, self.rotation) + self.translation

    def mulInv(self, v: Vec3):
        return rotateXZ(v - self.translation, (-self.rotation + 4) % 4)

    def compose(self, transform):
        """ Essentially a * operator. """
        return Transform(
            translation = self.translation + rotateXZ(transform.translation, self.rotation),
            rotation    = (self.rotation + transform.rotation) % 4
        )

    def composeInv(self, transform):
        """ Essentially a "multiply-with-inverse" operator. """
        rotation = (self.rotation - transform.rotation + 4) % 4
        return Transform(
            translation = self.translation - rotateXZ(transform.translation, rotation),
            rotation    = rotation
        )

    def push(self, transform):
        """ Essentially a *= operator. """
        self.translation += rotateXZ(transform.translation, self.rotation)
        self.rotation = (self.rotation + transform.rotation) % 4

    def pop(self, transform):
        """ The inverse of push. Essentially a "multiply-assign-with-inverse" operator. """
        self.rotation = (self.rotation - transform.rotation + 4) % 4
        self.translation -= rotateXZ(transform.translation, self.rotation)


@dataclass
class Rect:
    offset: Vec2 = field(default_factory=vec2)
    size:   Vec2 = field(default_factory=vec2)

    def begin(self):
        return self.offset

    def end(self):
        return self.begin() + self.size

    def middle(self):
        return self.size // 2

    def inner(self):
        return (
            vec2(x, y)
            for y in range(self.begin()[1], self.end()[1])
            for x in range(self.begin()[0], self.end()[0])
        )

    def __str__(self):
        return f"{self.begin()} - {self.end()}"


@dataclass
class Area:
    offset: Vec3 = field(default_factory=vec3)
    size:   Vec3 = field(default_factory=vec3)

    def begin(self):
        return self.offset

    def end(self):
        return self.begin() + self.size

    def middle(self):
        return self.size // 2

    def inner(self):
        return (
            vec3(x, y, z)
            for z in range(self.begin()[2], self.end()[2])
            for y in range(self.begin()[1], self.end()[1])
            for x in range(self.begin()[0], self.end()[0])
        )

    def __str__(self):
        return f"{self.begin()} - {self.end()}"
