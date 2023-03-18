from unittest.mock import DEFAULT
from glm import ivec3

from gdpc.vector_tools import UP, Box
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox

import models


DEFAULT_PIPE_BLOCK = [
    Block("stone_bricks"), Block("cracked_stone_bricks"), Block("stone"), Block("andesite"), Block("cobblestone")
]


def build_chimney(editor: Editor, position: ivec3, height: int, pipe_block: Block = DEFAULT_PIPE_BLOCK):
    placeBox(editor, Box(position, ivec3(1, height-1, 1)), pipe_block)
    models.chimney_top.build(editor, Transform(position + ivec3(-1, height-1, -1)))
