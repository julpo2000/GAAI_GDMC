from dataclasses import dataclass

from gdpc import interface

from vectors import Transform
from block import Block


@dataclass
class VectorInterface:
    transform: Transform = Transform()

    def localToGlobal(self, t: Transform):
        return self.transform.compose(t)

    def globalToLocal(self, t: Transform):
        return self.transform.composeInv(t)

    def placeBlock(self, t: Transform, block: Block, replace=None):
        if not isinstance(t, Transform): t = Transform(t)
        gt = self.localToGlobal(t)
        # print(f"Placing {block.toString(gt.rotation)} at {gt.translation}")
        interface.placeBlock(gt.translation[0], gt.translation[1], gt.translation[2], block.toString(gt.rotation), replace)
