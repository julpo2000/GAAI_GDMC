from operator import itemgetter, attrgetter

from glm import ivec2, ivec3
import numpy as np
from scipy import ndimage

from agents.plot import RoadPiece, Road
from mc.static_block_lists import TREE_BLOCKS, AIR_BLOCKS
from mc.vectorUtil import DOWN, UP, DIRECTIONS_AROUND_IN_PLANE, Rect, Transform, addY, Area, l1Distance, dropY, line_to_pixels, perpendicular, distance, to_basis_vector
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRectOutline, placeXStripedArea, placeList, placeLine
import matplotlib.pyplot as plt

from util.util import stdoutToStderr
with stdoutToStderr(): # GDPC outputting to stdout on import messes with some scripts
    from gdpc import interface # Import interface for runCommand

import concurrent.futures # asynchronous for runCommand

from mc.worldData import WorldData
from structures.foundation import GroundExtendingFoundation
from util.range import Range

import models


def build_road_piece(itf: Interface, world_data, road: Road, roadpiece: RoadPiece):

    locations = roadpiece.get_final_pixel_heights(world_data=world_data)
    placeList(itf, locations, Block(road.block_pallete[(road.id - 1) % len(road.block_pallete)]))
    for location in locations:
        GroundExtendingFoundation().build_column(itf, world_data, location + DOWN)

    for px in locations:
        area_air = Area(px + ivec3(0, 1, 0), ivec3(1, 7, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(itf, blocks_to_replace, Block("air"))

        # very simple tunnel mechanic
        roof_area = Area(px + ivec3(0, 7, 0), ivec3(1, 1, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(roof_area)
        blocks_to_replace2 = world_data.check_blocks_for_type(blocks_to_replace, types=TREE_BLOCKS, inverse=True)
        placeList(itf, blocks_to_replace2, Block("stone_bricks"))

    # Place lamp posts. TODO: perhaps this should be done at the planning stage.
    # there's this beautiful roadpiece.center_pixels field, but it's not always set :'(
    # We'll have to make do with roadpiece.nodes.
    # This code probably repeats a lot of the plotAgent's logic, and is also quite horrible.
    road_direction = to_basis_vector(roadpiece.nodes[1] - roadpiece.nodes[0])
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
        if   perp.x < 0: rotation = 2
        elif perp.x > 0: rotation = 0
        elif perp.y < 0: rotation = 3
        elif perp.y > 0: rotation = 1
        else: raise RuntimeError("This shouldn't happen")
        lamp_post.build(itf, Transform(addY(point, height), rotation) @ Transform(ivec3(-(lamp_post.size.x-2), 0, -1)))

        # Place signs
        itf.placeBlock(Transform(addY(point, height), rotation) @ Transform(ivec3(-1, 1, 0)), Block("minecraft:spruce_wall_sign", facing='west'))

        # Make sure everything is placed before we change NBT data
        itf.sendBufferedBlocks()

        # Change the NBT data of the sign using the data command to display road name and city name
        # Calculate local coordinates 
        sign_local_coords = itf.localToGlobal(Transform(addY(point, height), rotation) @ Transform(ivec3(-1, 1, 0))).translation
        sign_command = "data modify block " + str(sign_local_coords.x) + " " + str(sign_local_coords.y) + " " + str(sign_local_coords.z) 
        # Road name
        with concurrent.futures.ThreadPoolExecutor() as executor:
            road_name_command = str(sign_command + " Text1 set value '{\"text\":\"" + str(road.name) + "\"}'")
            city_off_command = str(sign_command + " Text3 set value '{\"text\":\"City off\"}'")
            city_name_command = str(sign_command + " Text4 set value '{\"text\":\"" + str(world_data.city_name) + "\"}'")
            interface.runCommand(sign_command + " Text1 set value '{\"text\":\"" + str(road.name) + "\"}'")
            executor.submit(interface.runCommand, road_name_command)
            executor.submit(interface.runCommand, city_off_command)
            executor.submit(interface.runCommand, city_name_command)
        print("Lamppost coords", Transform(addY(point, height), rotation) @ Transform(ivec3(-(lamp_post.size.x-3), 0, -1)))




def build_bridge(itf: Interface, world_data: WorldData, road: Road, roadpiece: RoadPiece):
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
    print("half length: ", half_length, " max height: ", max_height, " bridge coeficient: ", bridge_coefficient)

    middle_pixel = main_sequence_pixels[half_length]
    print("road vector: ", road_vector)
    print("perp vector: ", perpendicular(road_vector))
    print("total: ", middle_pixel + (perpendicular(road_vector) / max(road_vector)))

    center_line = [middle_pixel + i*perpendicular(road_vector) / max(road_vector) for i in range(-2, 3)]

    locations = roadpiece.get_final_pixel_heights(world_data=world_data)
    for px in locations:
        area_air = Area(px + UP, ivec3(1, 60, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(itf, blocks_to_replace, Block("air"))

    for px in locations:
        min_distance = max(1, min(distance(dropY(px), node) for node in center_line))
        print(min_distance)
        added_height = max(0, max_height - bridge_coefficient*min_distance**2)
        print(added_height)
        if added_height > 0:
            block = Block("oak_planks")
        else:
            block = Block(road.block_pallete[(road.id - 1) % len(road.block_pallete)])
        px.y += added_height
        itf.placeBlock(px, block)

    # support pillar in center of bride
    for px in locations:
        if dropY(px) == middle_pixel:
            bridge_height = px.y
            pillar_top = addY(middle_pixel, bridge_height - 1)
            placeLine(itf, pillar_top, pillar_top - UP*20, Block("mossy_stone_bricks"))

            for dir in DIRECTIONS_AROUND_IN_PLANE:
                if pillar_top + dir not in locations and pillar_top + dir + UP in locations:
                    itf.placeBlock(pillar_top + dir, block=Block("stone_brick_slab", otherData="type=top"))


    # for px in center_line:
    #     height = world_data.heightmap[px.x, px.y]
    #     itf.placeBlock(addY(px, height + 4), block=Block("red_wool"))
    #
    # for px in main_sequence_pixels:
    #     location = addY(px, world_data.heightmap[px[0], px[1]])
    #     itf.placeBlock(location, block=Block("polished_andesite"))



def order_nodes(nodes, node1):
    return sorted(nodes, key=lambda node: l1Distance(ivec2(node[0], node[1]), node1), reverse=True)
