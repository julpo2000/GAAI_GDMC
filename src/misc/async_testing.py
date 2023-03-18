import os
from copy import deepcopy
from glm import ivec2
from gdpc.geometry import placeRect, placeLine, placeCuboid, placeRectOutline
from gdpc.transform import Transform
from gdpc.vector_tools import addY, Box, Rect
from gdpc.editor import Editor
from gdpc.block import Block
import cProfile
import pstats
import concurrent.futures

script_dir = os.path.dirname(os.path.realpath(__file__))
PROFILE_PATH = f"{script_dir}/../cprofile/runtime_analysis.prof"


def place_useless_blocks(editor: Editor, build_rect, y):
    transform = Transform(addY(build_rect.offset))
    editor.transform.push(transform)

    rect = Rect(size=ivec2(50, 50), offset=ivec2(30, 30))
    placeRect(editor, rect, block=Block("oak_planks"), y=y)
    editor.flushBuffer()
    editor.transform.pop(transform)


def normal_placing(editor, build_rect):
    y = 10
    for i in range(10):
        place_useless_blocks(editor, build_rect, y)
        y += 1


def async_placing(editor, build_rect):
    print("do this in a superflat world to see the blocks :)")
    y = 25
    with concurrent.futures.ThreadPoolExecutor() as executor:
        for i in range(10):
            new_editor = Editor(deepcopy(editor.transform), buffering=True)
            executor.submit(place_useless_blocks, new_editor, build_rect, y)
            y += 1


def async_vs_normal():
    profiler = cProfile.Profile()
    profiler.enable()

    editor = Editor(buffering=True)
    build_rect = editor.getBuildArea().toRect()
    print(f"Build area: {build_rect}")


    async_placing(editor, build_rect)
    normal_placing(editor, build_rect)

    # close and safe profiler data
    profiler.disable()
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    profiler.dump_stats(PROFILE_PATH)
