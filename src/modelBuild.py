#!/usr/bin/env python3

# Builds the model read from standard in at the bottom left corner of the buildarea.
# Used for testing

import sys
from glm import ivec3 # Import needed for eval

from util.util import eprint
from mc.vectorUtil import vecString, Transform, Area, rotatedAreaTransform
from mc.interface import getBuildArea, Interface
from mc.block import Block # Import needed for eval
from mc.model import Model


ROTATION=0


def main():
    modelString = sys.stdin.read()
    model: Model = eval(modelString) # pylint: disable=eval-used

    buildArea = getBuildArea()

    eprint(f"Building model at {vecString(buildArea.offset)}")

    itf = Interface(Transform(buildArea.offset), buffering=True)
    model.build(itf, rotatedAreaTransform(Area(size=model.size), ROTATION))


if __name__ == '__main__':
    main()
