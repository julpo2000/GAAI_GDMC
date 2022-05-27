from typing import List
import random
from glm import ivec2

from mc.vectorUtil import UP, Rect, Transform, addY, centeredSubRectOffset, dropY, rotateSize2D, rotatedAreaTransform
from mc.interface import Interface
from mc.worldData import WorldData


def toCenterTransform(rect: Rect, structure_size: ivec2, y: int = 0):
    """
    Returns a transform that translates a structure of size [structure_size] such that it is
    centered in [rect].
    """
    return Transform(addY(centeredSubRectOffset(rect, structure_size), y))


def toRotationTransform(rect: Rect, rotation: int, y: int = 0):
    """
    Returns (transform, size) such that [transform] maps the rect <(0,0) - [size]> to [rect], under
    [rotation].
    """
    return rotatedAreaTransform(rect.toArea(y), rotation), rotateSize2D(rect.size, rotation)


def toFittingRotationTransform(rect: Rect, structure_size: ivec2, y: int = 0):
    """
    Returns (transform, size) such that [transform] maps the rect <(0,0) - [size]> to [rect] and
    [structure_size] fits in [size]. If there are multiple rotations that achieve this, one is
    chosen at random. If there is no rotation that achieves this, a rotation is selected fully
    randomly.
    """
    rotation_candidates: List[int] = []
    if structure_size.x <= rect.size.x and structure_size.y <= rect.size.y:
        rotation_candidates += [0,2]
    if structure_size.x <= rect.size.y and structure_size.y <= rect.size.x:
        rotation_candidates += [1,3]
    if not rotation_candidates: # Cannot fit
        rotation_candidates = [0,1,2,3]
    rotation = random.choice(rotation_candidates)
    return toRotationTransform(rect, rotation, y)


def toHorizontalTransform(rect: Rect, y: int = 0):
    """
    Returns (transform, size) such that [transform] maps the rect <(0,0) - [size]> to [rect] and
    size.x >= size.y. If there are multiple rotations that achieve this, one is chosen at random.
    """
    if rect.size.x > rect.size.y:
        rotation_candidates = [0,2]
    elif rect.size.x < rect.size.y:
        rotation_candidates = [1,3]
    else:
        rotation_candidates = [0,1,2,3]
    rotation = random.choice(rotation_candidates)
    return toRotationTransform(rect, rotation, y)


def toRotationCenterTransform(rect: Rect, rotation: int, structure_size: ivec2, y: int = 0):
    """
    Like toRotationTransform(), but only returns a transform that addionally translates a
    structure of size [structure_size] such that it is centered in in the transformed [rect].
    """
    t1, size = toRotationTransform(rect, rotation, y)
    t2 = toCenterTransform(Rect(size=size), structure_size)
    return t1 @ t2


def toFittingRotationCenterTransform(rect: Rect, structure_size: ivec2, y: int = 0):
    """
    Like toFittingRotationTransform(), but only returns a transform that addionally translates a
    structure of size [structure_size] such that it is centered in in the transformed [rect].
    """
    t1, size = toFittingRotationTransform(rect, structure_size, y)
    t2 = toCenterTransform(Rect(size=size), structure_size)
    return t1 @ t2


def toHorizontalCenterTransform(rect: Rect, structure_size: ivec2, y: int = 0):
    """
    Like toHorizontalTransform(), but only returns a transform that addionally translates a
    structure of size [structure_size] such that it is centered in in the transformed [rect].
    """
    t1, size = toHorizontalTransform(rect, y)
    t2 = toCenterTransform(Rect(size=size), structure_size)
    return t1 @ t2


def doorToBottomTransform(rect: Rect, doorPosition: ivec2, y: int = 0):
    """
    Returns (transform, size, doorX) such that [transform] maps the rect <(0,0) - [size]> to [rect]
    under the rotation that moves ([doorX], 0) to [doorPosition].
    Note that this means that [doorPosition] should be relative to [rect].
    """
    if doorPosition.y == 0:
        rotation = 0
    elif doorPosition.x == rect.size.x - 1:
        rotation = 1
    elif doorPosition.y == rect.size.y - 1:
        rotation = 2
    elif doorPosition.x == 0:
        rotation = 3
    else:
        raise ValueError("The door is not at the edge of the rect")

    transform = rotatedAreaTransform(rect.toArea(y), rotation)
    size      = rotateSize2D(rect.size, rotation)

    doorPosition = dropY(transform.invApply(addY(doorPosition + rect.offset)))
    assert doorPosition.y == 0, "Wait, what?"

    return transform, size, doorPosition.x


def get_height(itf: Interface, world_data: WorldData, vec: ivec2):
    """ Returns the height with respect to [itf] at [vec], given in local coordinates with respect
        to [itf]. """
    world_data_vec = world_data.to_map_space_2D(itf.transform, vec)
    height: int = world_data.heightmap[world_data_vec.x, world_data_vec.y]
    return itf.transform.invApply(UP * height).y


def get_random_wood_type(world_data: WorldData, default: str = "oak"):
    """ Returns a random wood type from [world_data], or [default] if there are none. """
    return random.choice(world_data.wood_types) if world_data.wood_types else default
