from typing import List
import random

import numpy as np
from scipy import ndimage
from glm import ivec2, ivec3
from gdpc.lookup import DYE_COLORS

from util.util import circle_mask_array

from gdpc.vector_tools import Box, Rect, addY
from mc.legacy_functions import find_point_closest_to_rect, is_rect_horizontal_to_points, is_rect_vertical_to_points,\
    placeList
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeCuboid
from mc.static_block_lists import TREE_BLOCKS, AIR_BLOCKS
from mc.map_matrix import NormalMappedMatrix
from mc.worldData import WorldData

from agents.plot import Plot, Road
from agents.wall import Wall


ROAD_SERVICE_DISTANCE = 9


_road_service_structure = circle_mask_array(
    (2*ROAD_SERVICE_DISTANCE+1, 2*ROAD_SERVICE_DISTANCE+1),
    (ROAD_SERVICE_DISTANCE, ROAD_SERVICE_DISTANCE),
    ROAD_SERVICE_DISTANCE
)


class World:
    chronicle: str

    def __init__(self, build_rect: Rect, world_data: WorldData):
        self.build_rect = build_rect
        self.world_data = world_data
        self.road_map = NormalMappedMatrix(build_rect) # DO NOT EDIT THIS DIRECTLY, else road_service_map will become out-of-date. Use process_road_pixels instead. Or call regenerate_road_serviced_map manually.
        self.road_serviced_map = NormalMappedMatrix(build_rect)
        self.plot_map = NormalMappedMatrix(build_rect)
        self.water_plot_map = NormalMappedMatrix(build_rect)
        self.expanded_plot_map = NormalMappedMatrix(build_rect)
        self.wall_map = NormalMappedMatrix(build_rect)
        self.walled_in_map = NormalMappedMatrix(build_rect)
        self.farm_map = NormalMappedMatrix(build_rect)
        self.start_year = random.randint(1400,1600)

        self.road_agents = []

        self.plots: List[Plot] = []
        self.roads: List[Road] = []
        self.walls: List[Wall] = []
        self.water_plots: List[Plot] = []
        self.misc_plots:  List[Plot] = []

        self.city_color = random.choice(list(DYE_COLORS))
        print("city color: ", self.city_color)

        self.food = 0
        self.population = 0
        self.free_workers = 0
        self.goods = 0
        self.income = 0

    def add_plot(self, plot: Plot):
        self.plots.append(plot)
        self.plot_map.set_rect(plot.rect, 1)

    def add_water_plot(self, plot: Plot):
        self.water_plots.append(plot)
        self.water_plot_map.set_rect(plot.rect, 1)

    def add_misc_plot(self, plot: Plot, bulldoze=False):
        if bulldoze:
            for px in plot.rect.inner:
                self.remove_plot([px])

        self.misc_plots.append(plot)
        self.plot_map.set_rect(plot.rect, 1)

    def remove_plot(self, plot_locs: List[ivec2]):
        for plot_loc in plot_locs:
            # find matching plot in plot list, remove and regenerate map
            if self.plot_map.get(plot_loc) == 0:
                continue

            for plot in self.plots:
                if plot_loc in plot.rect.inner:
                    if plot.critical:
                        return False
                    self.plots.remove(plot)
                    self.regenerate_plot_map()

            for plot in self.misc_plots:
                if plot_loc in plot.rect.inner:
                    if plot.critical:
                        print("lmao some idiot tried to road over the church")
                        return False
                    self.misc_plots.remove(plot)
                    self.regenerate_plot_map()

            if self.plot_map.get(plot_loc) == 0:
                continue
            else:
                print("yo wtf? remove_plot()")
        return True

    def regenerate_plot_map(self):
        self.plot_map = NormalMappedMatrix(self.build_rect)

        for plot in self.plots + self.misc_plots:
            self.plot_map.set_rect(plot.rect, 1)

    def get_used_plots(self):
        return [plot for plot in self.plots if plot.building_type is not None]

    def get_unused_plots(self):
        return [plot for plot in self.plots if plot.building_type is None]

    def build_debug_blueprint(self, editor: Editor, transform = Transform()):
        print("starting blueprint build..")

        full_transform = transform @ Transform(addY(self.build_rect.offset))
        editor.transform.push(full_transform)

        # Roads
        for road in self.roads:
            for roadpiece in road.road_pieces:
                locations = roadpiece.get_final_pixel_heights(world_data=self.world_data)
                if roadpiece.is_special_road:
                    block = Block(list(DYE_COLORS)[road.id % len(DYE_COLORS)] + "_wool")
                    if roadpiece.is_bridge:
                        block = Block("blue_wool")
                    for px in roadpiece.center_pixels:
                        height = self.world_data.heightmap[px.x, px.y] + 1
                        editor.placeBlock(addY(px, height + 1), block=block)

                placeList(editor, locations, Block(DYE_COLORS[road.id % len(DYE_COLORS)] + "_wool"))

                for px in locations:
                    area_air = Box(px + ivec3(0, 1, 0), ivec3(1, 7, 1)).inner
                    blocks_to_replace = self.world_data.get_non_air_blocks(area_air)
                    placeList(editor, blocks_to_replace, Block("air"))

                    roof_area = Box(px + ivec3(0, 7, 0), ivec3(1, 1, 1)).inner
                    blocks_to_replace = self.world_data.get_non_air_blocks(roof_area)
                    blocks_to_replace2 = self.world_data.check_blocks_for_type(blocks_to_replace, types=TREE_BLOCKS + AIR_BLOCKS, inverse=True)
                    placeList(editor, blocks_to_replace2, Block("stone_bricks"))

                for piece in road.road_pieces:
                    for node in piece.nodes:
                        height = self.world_data.heightmap[node.x, node.y] + 2
                        placeCuboid(editor, first=addY(node, height), last=addY(node, height + 1),
                                    block=Block("purple_wool"))

        # Plots
        for plot in self.plots:
            height = plot.height

            area = Rect(plot.rect.offset, plot.rect.size).toBox(offsetY=height, sizeY=1)
            placeBox(editor, area,  Block("red_wool"))

            area_air = Rect(plot.rect.offset, plot.rect.size).toBox(offsetY=height + 1, sizeY=10).inner
            blocks_to_replace = self.world_data.get_non_air_blocks(area_air)
            placeList(editor, blocks_to_replace, Block("air"))

            placeCuboid(editor, first=addY(plot.door, height), last=addY(plot.door, height),
                        block=Block("yellow_wool"))
            placeCuboid(editor, first=addY(plot.rect.middle, height),
                        last=addY(plot.rect.middle, height) + ivec3(1, 0, 1),
                        block=Block(DYE_COLORS[plot.road_id % len(DYE_COLORS)] + "_wool"))

            placeCuboid(editor, first=addY(plot.road_edge, height), last=addY(plot.road_edge, height + 1),
                        block=Block("green_wool"))

        # Walls
        points = np.nonzero(self.wall_map.map)
        heights = self.world_data.heightmap[points]
        placeList(
            editor,
            [ivec3(points[0][i], heights[i], points[1][i]) for i in range(len(heights))],
            Block("stone_bricks")
        )
        for wall in self.walls:
            height = self.world_data.heightmap[tuple(wall.nodes[0])]
            placeBox(editor, Box(addY(wall.nodes[0], height + 1), ivec3(1,3,1)), Block("red_concrete"))

        editor.transform.pop(full_transform)

    def process_new_road_pixels(self, new_pixels: List[ivec2]):
        for px in new_pixels:
            self.road_map.set(px, 1)
        self.regenerate_road_serviced_map()

    def regenerate_road_serviced_map(self):
        self.road_serviced_map.map = ndimage.binary_dilation(self.road_map.map, _road_service_structure)

    def get_road_from_id(self, road_id: int):
        for road in self.roads:
            if road.id == road_id:
                return road
        raise KeyError("invalid road id")

    def get_road_from_node(self, node: ivec2):
        for road in self.roads:
            for road_piece in road.road_pieces:
                if node in road_piece.nodes:
                    return road
        raise KeyError("node is not part of road network")

    def find_closest_road_point(self, point: ivec2):
        """ Returns a closest road point, according to the L1 distance """
        point_array = np.array([point.x, point.y])
        road_points_t = np.argwhere(self.road_map.map)
        closest_road_point = road_points_t[np.argmin(np.sum(np.abs(road_points_t - point_array), axis=1))]
        return ivec2(closest_road_point[0], closest_road_point[1])

    def find_road_point_closest_to_rect(self, rect: Rect):
        """ Returns a road point closest to [rect] and the point of [rect] it is closest to,
            according to the L1 distance """
        return find_point_closest_to_rect(rect, np.argwhere(self.road_map.map))

    def is_rect_horizontal_to_road(self, rect: Rect):
        """ Returns whether [rect] is horizontally oriented against its closest road """
        return is_rect_horizontal_to_points(rect, np.argwhere(self.road_map.map))

    def is_rect_vertical_to_road(self, rect: Rect):
        """ Returns whether [rect] is vertically oriented against its closest road """
        return is_rect_vertical_to_points(rect, np.argwhere(self.road_map.map))
