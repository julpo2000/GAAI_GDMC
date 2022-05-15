import copy
from typing import List
import numpy as np
from glm import ivec2, ivec3
from mc.map_matrix import NormalMappedMatrix
from mc.worldData import WorldData
from structures.debugHouse import DebugHouse

from util.polar_coords import PolarCoords

from mc.vectorUtil import XYZ, Area, length, length2, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeCuboid, placeList

from .building import Building
from .plot import Plot, Road, RoadPiece

import matplotlib.pyplot as plt
from gdpc.lookup import COLORS
from mc.static_block_lists import TREE_LOGS, TREE_BLOCKS, AIR_BLOCKS


def get_block_type(buildingType: Building.Type):
    if buildingType is Building.Type.Farm:
        return "brown_wool"
    if buildingType is Building.Type.Residential:
        return "lime_wool"
    if buildingType is Building.Type.Industry:
        return "yellow_wool"
    if buildingType is Building.Type.Commerce:
        return "blue_wool"
    if buildingType is Building.Type.Entertainment:
        return "magenta_wool"
    raise ValueError("Invalid building type")


class World:
    food = 0
    population = 0
    free_workers = 0
    goods = 0
    income = 0
    buildings: List[Building] = []

    def __init__(self, build_rect: Rect, world_data: WorldData):
        self.build_rect = build_rect
        self.world_data = world_data
        self.road_map = NormalMappedMatrix(build_rect)
        self.plot_map = NormalMappedMatrix(build_rect)
        self.wall_map = NormalMappedMatrix(build_rect)
        self.walled_in_map = NormalMappedMatrix(build_rect)
        self.plot_map.map += self.world_data.structure_map
        self.road_agents = []

        self.plots: List[Plot] = []
        self.roads: List[Road] = []

    def add_plot(self, plot: Plot):
        self.plots.append(plot)
        self.plot_map.set_rect(plot.rect, 1)
        self.plot_map.set(plot.door, 2)
        self.plot_map.set(plot.rect.offset, 3)

    def remove_plot(self, plot_loc: ivec2):
        # find matching plot in plot list, remove and regenerate map
        if self.plot_map.get(plot_loc) == 0:
            return True

        for plot in self.plots:
            if plot_loc in plot.rect.inner:
                self.plots.remove(plot)
                self.regenerate_plot_map()

        if self.plot_map.get(plot_loc) == 0:
            return True
        else:
            print("yo wtf?")

    def regenerate_plot_map(self):
        self.plot_map = NormalMappedMatrix(self.build_rect)
        self.plot_map.map += self.world_data.structure_map
        for plot in self.plots:
            self.plot_map.set_rect(plot.rect, 1)
            self.plot_map.set(plot.door, 2)
            self.plot_map.set(plot.rect.offset, 3)

    def generate_coords(self, size: int):
        if self.buildings:
            avg: float = np.mean([length(building.rect.middle) for building in self.buildings])
            furthest_building: Building = max(self.buildings, key=lambda building: length2(building.rect.middle))
            furthest_building_distance = length(furthest_building.rect.middle)
            max_r: float =  (avg * furthest_building_distance)**0.55 + (furthest_building.rect.size.x/2.0) + (size/2.0) + 1 # TODO Arthur note: That .55 is a magic number to me. Also, yeah, you only used size.x
        else:
            avg   = 0.0
            max_r = 1.0
        r = np.random.uniform((1*avg)**0.6, max_r)
        theta = np.random.uniform()
        center = ivec2(PolarCoords(r, theta).to_cartesian()) # round?
        half_size_end   = int(size / 2.0)
        half_size_start = int((size-0.5) / 2.0)
        half_diagonal_start = ivec2(half_size_start, half_size_start)
        half_diagonal_end   = ivec2(half_size_end,   half_size_end)
        start = center - half_diagonal_start
        end   = center + half_diagonal_end
        # half_size = (size / 2.0) - 0.001
        # r_start = r-half_size
        # r_end = r+half_size
        # end = np.round(PolarCoords(r_end, theta).to_cartesian())
        # start = np.round(PolarCoords(r_start, theta).to_cartesian())
        return Rect(start, end - start + 1)

    def build(self, itf: Interface, transform: Transform):
        itf.transform.push(transform)

        for building in self.buildings:
            block_type = get_block_type(building.type)
            placeArea(itf, building.plot.rect.toArea(sizeY=1), Block(block_type))

        itf.transform.pop(transform)

    def build_roads_layout(self, itf: Interface, transform: Transform):
        itf.transform.push(transform)

        # Roads
        for road in self.roads:
            locations = road.generate_road_pixel_heights(world_data=self.world_data)
            placeList(itf, locations, Block(COLORS[road.id % len(COLORS)] + "_wool"))

            for px in locations:
                area_air = Area(px + ivec3(0, 1, 0), ivec3(1, 40, 1)).inner
                blocks_to_replace = self.world_data.get_non_air_blocks(area_air)
                placeList(itf, blocks_to_replace, Block("air"))

            for piece in road.road_pieces:
                for node in piece.nodes:
                    height = self.world_data.heightmap[node.x, node.y] + 2
                    placeCuboid(itf, first=addY(node, height), last=addY(node, height + 1),
                                block=Block("purple_wool"))

        # Plots
        for plot in self.plots:
            height = plot.height

            # rect = Rect(plot.rect.offset + offset, plot.rect.size)
            # debugHouse = DebugHouse()
            # debugHouse.build(itf, rect, height, plot.door - plot.rect.offset)

            area = Rect(plot.rect.offset, plot.rect.size).toArea(offsetY=height, sizeY=1)
            placeArea(itf, area,  Block("red_wool"))

            area_air = Rect(plot.rect.offset, plot.rect.size).toArea(offsetY=height + 1, sizeY=10).inner
            blocks_to_replace = self.world_data.get_non_air_blocks(area_air)
            placeList(itf, blocks_to_replace, Block("air"))

            placeCuboid(itf, first=addY(plot.door, height), last=addY(plot.door, height),
                        block=Block("yellow_wool"))
            placeCuboid(itf, first=addY(plot.rect.middle, height),
                        last=addY(plot.rect.middle, height) + ivec3(1, 0, 1),
                        block=Block(COLORS[plot.road_id % len(COLORS)] + "_wool"))

            placeCuboid(itf, first=addY(plot.road_edge, height), last=addY(plot.road_edge, height + 1),
                        block=Block("green_wool"))

        # Walls
        pixels = np.nonzero(self.wall_map.map)
        heights = self.world_data.heightmap[pixels]
        placeList(
            itf,
            [ivec3(pixels[0][i], heights[i], pixels[1][i]) for i in range(len(heights))],
            Block("stone_bricks")
        )

        itf.transform.pop(transform)

    def process_new_road_pixels(self, new_pixels):
        for px in new_pixels:
            self.road_map.set(px, 1)

        # for road in self.roads:
        #     if road.id == road_id:
        #         road.pixels += new_pixels
        #
        #         if nodes:
        #             road.road_pieces.append(RoadPiece(nodes=nodes, pixels=new_pixels))
        #         else:
        #             if len(road.nodes) == 2:
        #                 road.road_pieces.append(RoadPiece(nodes=copy.deepcopy(road.nodes), pixels=new_pixels))
        #
        #         if nodes:
        #             if nodes[0] == road.nodes[0]:
        #                 road.nodes.insert(0, nodes[1])
        #             elif nodes[0] == road.nodes[-1]:
        #                 road.nodes.append(nodes[1])
        #             else:
        #                 print("bug in world.py process_new_road_pixels @#$()$#&*(#$&*(&#$(*&()*#$()&*#$)&(*#$)&@#$")

    def get_road_from_id(self, road_id):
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
