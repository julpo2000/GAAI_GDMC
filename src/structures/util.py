from glm import ivec2

from mc.vectorUtil import Rect, addY, dropY, rotateSize2D, rotatedAreaTransform


def doorToBottomTransform(rect: Rect, doorPosition: ivec2):
    """
    Returns (transform, size, doorX) such that [transform] maps the rect <(0,0) - [size]> to
    [rect] under the rotation that moves [doorPosition] to ([doorX], 0).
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

    transform = rotatedAreaTransform(rect.toArea(), rotation)
    size      = rotateSize2D(rect.size, rotation)

    doorPosition = dropY(transform.invApply(addY(doorPosition + rect.offset)))
    assert doorPosition.y == 0, "Wait, what?"

    return transform, size, doorPosition.x
