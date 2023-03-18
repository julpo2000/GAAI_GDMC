from glm import ivec2, ivec3

from util.range import Range

from gdpc.vector_tools import Box, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from mc.legacy_functions import placeList, line_to_pixels

from agents.plot import Road, RoadPiece
from agents.a_star import AStarRoadPath, AStarRoadPathAdvanced


def make_road_between_points(world, world_data, node1, node2, width=2, avoid_roads=False):
    start_point = node1
    end_point = node2
    AStarAgent = AStarRoadPath(road_map=world.road_map.map, building_map=world.plot_map.map, world_data=world_data,
                               start=start_point, goal=end_point, width=width, avoid_roads=avoid_roads)
    path = AStarAgent.get_path()
    if path is None:
        print("no A* path found")
        return None

    road_pieces = []
    all_nodes = [path[0]]
    all_pixels = []

    for index in range(10, len(path), 10):
        node1 = path[index - 10]
        node2 = path[index]
        pixels = line_to_pixels(Range(node1, node2), width=2)
        road_pieces.append(RoadPiece(nodes=(node1, node2), pixels=pixels))

        all_nodes.append(node2)
        all_pixels.append(pixels)

    return Road(id=100, nodes=all_nodes, pixels=all_pixels, width=2, road_pieces=road_pieces)


def test_road_a_star(world, world_data, width=2, avoid_roads=False):
    build_rect = world.build_rect
    start_point = ivec2(10, 10)
    end_point = build_rect.size - ivec2(10, 10)
    AStarAgent = AStarRoadPath(road_map=world.road_map.map, building_map=world.plot_map.map, world_data=world_data,
                               start=start_point, goal=end_point, width=width, avoid_roads=avoid_roads)
    path = AStarAgent.get_path()

    if path is None:
        print("no A* path found")
        return

    road_pieces = []
    all_nodes = [path[0]]
    all_pixels = []
    road_lenghts = 20

    for index in range(road_lenghts, len(path), road_lenghts):
        node1 = path[index - road_lenghts]
        node2 = path[index]
        pixels = tuple(line_to_pixels(Range(node1, node2), width=2))
        road_pieces.append(RoadPiece(nodes=(node1, node2), pixels=pixels))

        all_nodes.append(node2)
        all_pixels.append(pixels)

    road = Road(id=100, width=2, road_pieces=road_pieces)

    editor = Editor(buffering=True)
    editor.transform.push(Transform(addY(build_rect.offset, 0)))

    locations = road.generate_road_pixel_heights(world_data=world_data)
    placeList(editor, locations, Block("cobblestone"))

    for px in locations:
        area_air = Box(px + ivec3(0, 1, 0), ivec3(1, 40, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(editor, blocks_to_replace, Block("air"))

    editor.transform.pop(Transform(addY(build_rect.offset, 0)))
    editor.flushBuffer()


def test_advanced_road_a_star(world, world_data):
    editor = Editor(buffering=True)
    area = editor.getBuildArea()
    build_rect = area.toRect()
    start_point = ivec2(10, 10)
    end_point = build_rect.size - ivec2(10, 10)
    AStarAgent = AStarRoadPathAdvanced(road_map=world.road_map.map, building_map=world.plot_map.map,
                                       world_data=world_data, start=start_point, goal=end_point, road_width=2,
                                       road_piece_length=10)
    road_pieces = AStarAgent.get_path()
    all_nodes = []
    all_pixels = []
    for piece in road_pieces:
        all_nodes.append(piece.nodes[1])
        all_pixels.append(piece.pixels)

    road = Road(id=100, nodes=all_nodes, pixels=all_pixels, width=2, road_pieces=road_pieces)


    offset = area.offset
    offset.y = 0
    editor.transform.push(Transform(offset))

    locations = road.generate_road_pixel_heights(world_data=world_data)
    placeList(editor, locations, Block("cobblestone"))

    for px in locations:
        area_air = Box(px + ivec3(0, 1, 0), ivec3(1, 40, 1)).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air)
        placeList(editor, blocks_to_replace, Block("air"))

    editor.transform.pop(Transform(offset))
