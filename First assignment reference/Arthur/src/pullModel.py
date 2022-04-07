#!/usr/bin/env python3

import sys
from typing import List
import argparse

from util import eprint
from vectors import vec3, Transform, Area
from gdpcUtil import getBuildArea, getWorldSlice
from block import Block
from model import Model


def dumpModel(area: Area, rotation: int, filteredBlocks: List[str], filteredBlocksBecomeAir: bool):
    eprint(f"Model from {area}:\n")

    worldSlice = getWorldSlice(area)
    transform = Transform(
        translation = area.offset + vec3(
            area.size[0] - 1 if rotation in [1, 2] else 0,
            0,
            area.size[2] - 1 if rotation in [2, 3] else 0,
        ),
        rotation=rotation
    )

    model = Model(area.size)

    for vec in area.inner():
        blockCompound = worldSlice.getBlockCompoundAt(vec[0], vec[1], vec[2])
        block = Block("minecraft:air") if blockCompound is None else Block.fromBlockCompound(blockCompound, rotation)
        if str(block.name) in filteredBlocks:
            if filteredBlocksBecomeAir:
                block = Block("minecraft:air")
            else:
                continue
        localVec = transform.mulInv(vec)
        model.blocks[localVec[0]][localVec[1]][localVec[2]] = block

    print(
        repr(model)
            .replace(", axis=None",      "")
            .replace(", facing=None",    "")
            .replace(", otherData=None", "")
    )


def getArguments():
    parser = argparse.ArgumentParser(
        description="Scans in a model from an open Minecraft session and dumps it as a string"
    )
    parser.add_argument(
        "--area", "-a", type=str, required=False,
        help="The area from which the model is scanned, specified as [x1 y1 z1 x2 y2 z2] (inclusive). Example: \"0 64 0 20 84 20\". Defaults to the build area, which in turn defaults to [0 0 0 128 256 128]."
    )
    parser.add_argument(
        "--rotation", "-r", type=int, default=0,
        help="Rotation applied to the scanned model. Should be 0, 1, 2 or 3 (default 0). This is interpreted as the rotation with which the model area is viewed, so the /inverse/ of it is added to resulting model."
    )
    parser.add_argument(
        "--filter", type=str, required=False,
        help="List of blocks to exclude from the model. Air is always excluded, unless --include-air is used. Blocks should be specified with their namespaced ID, separated by commas, and with no additional whitespace. Example: \"minecraft:dirt,minecraft:grass_block\"."
    )
    parser.add_argument(
        "--include-air", action="store_true",
        help="Include air in the model. To include only specific types of air, use this in conjunction with --filter."
    )
    parser.add_argument(
        "--filtered-blocks-become-air", action="store_true",
        help="Replace filtered blocks with minecraft:air instead of None (even if minecraft:air is filtered out, which it is by default)"
    )
    return parser.parse_args()


def main():
    args = getArguments()

    if args.area is None:
        area = getBuildArea()
    else:
        coords = args.area.split(" ")
        if len(coords) != 6:
            eprint(f"Error: --area requires 6 coordinates, but {len(coords)} were given.")
            sys.exit(1)
        for i in range(6):
            coords[i] = int(coords[i])
        first = vec3(
            coords[0] if coords[0] <= coords[3] else coords[3],
            coords[1] if coords[1] <= coords[4] else coords[4],
            coords[2] if coords[2] <= coords[5] else coords[5],
        )
        last = vec3(
            coords[0] if coords[0] > coords[3] else coords[3],
            coords[1] if coords[1] > coords[4] else coords[4],
            coords[2] if coords[2] > coords[5] else coords[5],
        )
        area = Area(first, last - first + 1)

    rotation = args.rotation

    filteredBlocks = []
    if not args.include_air:
        filteredBlocks += ["minecraft:air","minecraft:cave_air","minecraft:void_air"]
    if args.filter is not None:
        filteredBlocks += args.filter.split(",")

    filteredBlocksBecomeAir = args.filtered_blocks_become_air

    dumpModel(area, rotation, filteredBlocks, filteredBlocksBecomeAir)


if __name__ == '__main__':
    main()
