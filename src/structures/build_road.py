from typing import List, Union
from operator import itemgetter

import numpy as np
from scipy import ndimage
from glm import ivec2, ivec3
from gdpc.lookup import VINES

from util.range import Range

from agents.plot import RoadPiece, Road

from gdpc.vector_tools import DOWN, UP, addY, Box, l1Distance, dropY, perpendicular, distance
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeLine
from gdpc.minecraft_tools import signBlock
from mc.legacy_functions import placeList, direction_to_rotation, line_to_pixels, to_axis_vector, DIRECTIONS_AROUND_IN_PLANE
from mc.static_block_lists import TREE_BLOCKS
from mc.worldData import WorldData

from structures.foundation import GroundExtendingFoundation

import models


def build_road_piece(editor: Editor, world_data, road: Road, roadpiece: RoadPiece, road_block: Block):
    locations = roadpiece.get_final_pixel_heights(world_data=world_data)

    for px in locations:
        area_air = Box(px + ivec3(0, 1, 0), ivec3(1, 7, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(editor, blocks_to_replace, Block("air"))

        # very simple tunnel mechanic
        # TODO broke after gdpc update
        # roof_area = Box(px + ivec3(0, 7, 0), ivec3(1, 1, 1)).inner
        # blocks_to_replace = world_data.get_non_air_blocks(roof_area)
        # blocks_to_replace2 = world_data.check_blocks_for_type(blocks_to_replace, types=TREE_BLOCKS | {"minecraft:snow",} | VINES, inverse=True)
        # placeList(editor, blocks_to_replace2, Block("stone_bricks"))

    for location in locations:
        editor.placeBlock(location, road_block)
        GroundExtendingFoundation().build_column(editor, world_data, location + DOWN)

    # Place lamp posts. TODO: perhaps this should be done at the planning stage.
    # there's this beautiful roadpiece.center_pixels field, but it's not always set :'(
    # We'll have to make do with roadpiece.nodes.
    # This code probably repeats a lot of the plotAgent's logic, and is also quite horrible.
    road_direction = to_axis_vector(roadpiece.nodes[1] - roadpiece.nodes[0])
    perp = perpendicular(road_direction)
    road_straight_points = line_to_pixels(Range(roadpiece.nodes[0], roadpiece.nodes[1]))
    for i in range(3, len(road_straight_points)-3):
        if i % 18 != 0: # Lamp post frequency
            continue
        point = road_straight_points[i]

        # These loops have a safety limit of 20 iterations, just in case.
        for _ in range(20):
            if point not in roadpiece.pixels:
                break
            point += perp
        if point in roadpiece.pixels: continue
        for _ in range(20):
            if point in roadpiece.pixels:
                break
            point -= perp
        if point not in roadpiece.pixels: continue

        height = roadpiece.get_pixel_height(world_data, point)

        lamp_post = models.lampPostSmall if road.width < 4 else models.lampPostLargeB
        # The following lines make assumpions about the shape and orientation of the lamp post models
        rotation = (direction_to_rotation(perp) + 3) % 4
        lamp_post.build(editor, Transform(addY(point, height), rotation) @ Transform(ivec3(-(lamp_post.size.x-2), 0, -1)))

        # Place signs
        with editor.pushTransform(Transform(addY(point, height), rotation)):
            editor.placeBlock(
                ivec3(-1, 1, 0),
                signBlock(
                "spruce",
                wall=True,
                facing='west',
                line1=road.name, line3="City of", line4=world_data.city_name
                )
            )


def build_bridge(editor: Editor, world_data: WorldData, road: Road, roadpiece: RoadPiece, road_block: Block):
    # yes this code is a nightmare, don't worry about it.
    min_x = min(roadpiece.pixels, key=itemgetter(0)).x
    max_x = max(roadpiece.pixels, key=itemgetter(0)).x
    min_y = min(roadpiece.pixels, key=itemgetter(1)).y
    max_y = max(roadpiece.pixels, key=itemgetter(1)).y
    x_size = max_x - min_x + 1
    y_size = max_y - min_y + 1

    road_vector = roadpiece.get_road_vector()

    pixel_map = np.zeros((x_size, y_size))
    for px in roadpiece.pixels:
        pixel_map[px.x - min_x, px.y - min_y] = 1

    eroded_map = ndimage.binary_erosion(pixel_map, iterations=road.width - 1)

    main_sequence_pixels = np.argwhere(eroded_map)
    ordered = order_nodes(main_sequence_pixels, roadpiece.nodes[0])

    main_sequence_pixels = []
    for px in ordered:
        main_sequence_pixels.append(ivec2(px[0], px[1]) + ivec2(min_x, min_y))

    slope = 0.25
    half_length = len(main_sequence_pixels) // 2
    max_height = half_length*slope + 1
    bridge_coefficient = max_height/(half_length**2)

    middle_pixel = main_sequence_pixels[half_length]

    center_line = [middle_pixel + i*perpendicular(road_vector) / max(road_vector) for i in range(-2, 3)]

    locations = roadpiece.get_final_pixel_heights(world_data=world_data)
    for px in locations:
        area_air = Box(px + UP, ivec3(1, 60, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(editor, blocks_to_replace, Block("air"))

    for px in locations:
        min_distance = max(1, min(distance(dropY(px), node) for node in center_line))
        added_height = max(0, max_height - bridge_coefficient*min_distance**2)
        if added_height > 0:
            block = Block("oak_planks")
        else:
            block = road_block
        px.y += added_height
        editor.placeBlock(px, block)

    # support pillar in center of bride
    for px in locations:
        if dropY(px) == middle_pixel:
            bridge_height = px.y
            pillar_top = addY(middle_pixel, bridge_height - 1)
            placeLine(editor, pillar_top, pillar_top - UP*20, Block("mossy_stone_bricks"))

            for dir in DIRECTIONS_AROUND_IN_PLANE:
                if pillar_top + dir not in locations and pillar_top + dir + UP in locations:
                    editor.placeBlock(pillar_top + dir, block=Block("stone_brick_slab", states={"type": "top"}))


    # for px in center_line:
    #     height = world_data.heightmap[px.x, px.y]
    #     editor.placeBlock(addY(px, height + 4), block=Block("red_wool"))
    #
    # for px in main_sequence_pixels:
    #     location = addY(px, world_data.heightmap[px[0], px[1]])
    #     editor.placeBlock(location, block=Block("polished_andesite"))



def order_nodes(nodes, node1):
    return sorted(nodes, key=lambda node: l1Distance(ivec2(node[0], node[1]), node1), reverse=True)
