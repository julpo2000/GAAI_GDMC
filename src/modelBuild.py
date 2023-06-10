#!/usr/bin/env python3

# Builds the model read from standard in at the bottom left corner of the buildarea.
# Used for testing

import sys
import os
import argparse
from glm import ivec3 # Import needed for eval

import structures.cellulair_structure.cell_house.cell_house_models
from util.util import eprint

from gdpc.vector_tools import Box
from gdpc.transform import Transform, rotatedBoxTransform
from gdpc.editor import Editor
from gdpc.block import Block # Import needed for eval
from gdpc.model import Model
import structures.cellulair_structure.cell_models
from mc.legacy_functions import vecString

import models


def get_arguments():
    parser = argparse.ArgumentParser(
        description="Builds a saved minecraft model in the build area"
    )
    parser.add_argument(
        "model", nargs="?", type=str,
        help = "The model to place (read from \"models.py\"). Ignored if --eval is used."
    )
    parser.add_argument(
        "-e", "--eval", action="store_true",
        help = "eval() a model string passed through standard in, instead of reading a model from the model file."
    )
    parser.add_argument(
        "-r", "--rotation", type=int, default=0,
        help = "Optional rotation to apply to the model. Must be one of {0,1,2,3}."
    )
    return parser.parse_args()


def main():
    args = get_arguments()
    if args.eval:
        modelString = sys.stdin.read()
        model: Model = eval(modelString) # pylint: disable=eval-used
    elif args.model is not None:
        model: Model = getattr(structures.cellulair_structure.cell_house.cell_house_models, args.model)
        # model: Model = getattr(structures.cellulair_structure.cell_models, args.model)
        # model: Model = getattr(models, args.model)
    else:
        eprint("Error: specify either a model name, or use --eval.\nUse --help for more info.")
        sys.exit(1)

    if args.rotation not in [0, 1, 2, 3]:
        eprint("Error: rotation must be one of {0,1,2,3}.")
        sys.exit(1)

    editor = Editor(buffering=True)

    buildArea = editor.getBuildArea()

    eprint(f"Building model at {vecString(buildArea.offset)}")

    with editor.pushTransform(Transform(buildArea.offset)):
        model.build(editor, rotatedBoxTransform(Box(size=model.size), args.rotation))

    editor.flushBuffer()


if __name__ == '__main__':
    main()
