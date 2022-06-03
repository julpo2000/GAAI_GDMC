from typing import Optional
import math
import random
from copy import deepcopy
from operator import itemgetter
from glm import ivec2
import numpy as np
from scipy.ndimage import binary_dilation

from mc.map_matrix import NormalMappedMatrix
from mc.vectorUtil import Rect, rect_slice, sum_of_rect, find_rectangles_in_array

from agents.wall_agent import WALL_REQUIRED_PLOT_MARGIN

from .agent import Agent
from .plot import Plot


class MiscBuildingsPlotAgent(Agent):
    def __init__(self, world, wall_step: int, exact_plot_size: ivec2, plot_name: str, start_step: int, every_n_steps: int = 5,
                 inside_wall_only: bool = False, outside_wall_only: bool = False, water_only: bool = False,
                 max_buildings: int = math.inf, road_horizontal_only: bool = False, road_vertical_only: bool = False,
                 flat_only: bool = False, min_slope_eval: float = -math.inf,
                 custom_eval_func=None, critical_importance=False, max_distance_from_road: int = 100,
                 doorX: Optional[int] = None, doorY: Optional[int] = None):
        assert doorX is None or doorY is None, "Cannot specify both doorX and doorY"
        super().__init__(world)
        self.non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)
        self.possible_rects = []

        self.exact_plot_size = exact_plot_size
        self.doorX = doorX
        self.doorY = doorY

        self.plot_name = plot_name

        self.wall_step  = wall_step
        self.start_step = start_step
        self.every_n_steps = every_n_steps
        self.max_buildings = max_buildings

        self.inside_wall_only = inside_wall_only
        self.outside_wall_only = outside_wall_only
        self.water_only = water_only
        self.horizontal_only = road_horizontal_only
        self.vertical_only = road_vertical_only
        self.flat_only = flat_only
        self.max_distance_from_road = max_distance_from_road

        self.min_slope_eval = min_slope_eval
        self.custom_eval_func = custom_eval_func

        self.critical_importance = critical_importance

    def step(self, n) -> None:
        # only try to find plot on appropriate step numbers (used to delay generation of certain features)
        if n % self.every_n_steps != 0 or n < self.start_step:
            return

        # never build more than the max allowed (self.max_buildings)
        current_amount = len([x for x in self.world.misc_plots if x.name == self.plot_name])
        if current_amount >= self.max_buildings:
            return

        # generate a map of areas that are already build up
        self.non_buildable_area.map = deepcopy(self.world.plot_map.map)
        self.non_buildable_area.map += self.world.road_map.map
        self.non_buildable_area.map += self.world.wall_map.map
        self.non_buildable_area.map += self.world.water_plot_map.map
        self.non_buildable_area.map += self.world.world_data.structure_map

        # critical important building can bulldoze other plots
        if self.critical_importance:
            self.non_buildable_area.map -= self.world.plot_map.map

        # Only build around roads (also saves a lot of time on large maps)
        # This check is rather coarse for non-square plots. We do a finer-grained test later on.
        area_to_check = binary_dilation(self.world.road_map.map, iterations=self.max_distance_from_road + max(self.exact_plot_size))

        # either build on land only or on water only
        if not self.water_only:
            self.non_buildable_area.map += self.world.world_data.water_map
            buildable_area = np.clip(area_to_check - np.clip(self.non_buildable_area.map, 0, 1), 0, 1)
        else:
            area_to_check = area_to_check.astype(int) * self.world.world_data.water_map
            buildable_area = np.clip(area_to_check - self.non_buildable_area.map, 0, 1)

        # either build inside or outside walled-off area
        if self.inside_wall_only:
            buildable_area *= self.world.walled_in_map.map
        if self.outside_wall_only:
            buildable_area *= (1 - self.world.walled_in_map.map)

        # stay enough squares away from the edge with everything
        edge_margin = 6 if self.start_step > self.wall_step else WALL_REQUIRED_PLOT_MARGIN
        edge_guard = np.zeros_like(buildable_area)
        edge_guard[edge_margin:-edge_margin, edge_margin:-edge_margin] = 1
        buildable_area *= edge_guard

        # don't allow any slope greater than 0.15 in the plot, even if the rest is flat
        if self.flat_only:
            small_slope_area = np.clip(deepcopy(self.world.world_data.slope_map), 0, 0.9)
            small_slope_area[small_slope_area < 0.15] = 1
            small_slope_area[small_slope_area < 1] = 0
            buildable_area *= small_slope_area.astype(int)

        # find all possible rects, also all rotated rects if it is not a square
        self.possible_rects = find_rectangles_in_array(buildable_area, exact_size=self.exact_plot_size)
        if self.exact_plot_size != self.exact_plot_size.yx:
            self.possible_rects += find_rectangles_in_array(buildable_area, exact_size=self.exact_plot_size.yx)

        # no possible placements for this rect size with these requirements
        if len(self.possible_rects) < 1:
            print(f"no spots for {self.plot_name} left")
            return

        # Create map used for the fine-grained road closeness test
        close_to_road_map = binary_dilation(self.world.road_map.map, iterations=self.max_distance_from_road).astype(int)

        # Try to find a good plot
        options = []
        door_offsets = [None]
        if self.doorX is not None:
            door_offsets = [ivec2(self.doorX, 0), ivec2(self.doorX, self.exact_plot_size.y-1)]
        elif self.doorY is not None:
            door_offsets = [ivec2(0, self.doorY), ivec2(self.exact_plot_size.x-1, self.doorY)]
        for door_offset in door_offsets:
            if not self.critical_importance:
                # try 100 times
                for i in range(100):
                    new_plot, evaluation = self.find_plot(close_to_road_map, door_offset=door_offset)
                    if new_plot:
                        options.append((new_plot, evaluation))
            else:
                # trying all rects...
                print(f"trying all {len(self.possible_rects)} possible rects to build {self.plot_name}")
                i = 0
                for rect in self.possible_rects:
                    i += 1
                    if i % 2500 == 0:
                        print(i)
                    new_plot, evaluation = self.find_plot(close_to_road_map, rect=rect, door_offset=door_offset)
                    if new_plot:
                        options.append((new_plot, evaluation))

        # no plot was found
        if len(options) == 0:
            print(f"was unable to find new {self.plot_name} plot")
            return

        # only use the best found plot, eval is done based on slope_score or with custom_eval_func
        (best_plot, best_eval) = max(options, key=itemgetter(1))
        self.commit_plot(best_plot)

    def find_plot(self, close_to_road_map: np.ndarray, rect: Optional[Rect] = None, door_offset: Optional[ivec2] = None):
        # evaluate random plot
        if rect is None:
            rect = random.choice(self.possible_rects)

        door_vec = None
        if door_offset is not None:
            # Account for transposed rects
            real_door_offset: ivec2 = door_offset if rect.size.x == self.exact_plot_size.x else door_offset.yx
            door_vec = rect.offset + real_door_offset

        # Fine-grained test for closeness to a road
        test_rect = Rect(door_vec, ivec2(1,1)) if door_vec is not None else rect
        if np.sum(rect_slice(close_to_road_map, test_rect)) == 0:
            return None, None

        # Horiontal/vertical to road test
        if self.horizontal_only and not self.world.is_rect_horizontal_to_road(rect): return None, None
        if self.vertical_only   and not self.world.is_rect_vertical_to_road(rect):   return None, None

        # TODO: make eval consider closeness of height at door position to average height
        evaluation = self.slope_eval_location(rect)
        if evaluation < self.min_slope_eval:
            return None, None

        # if a custom_eval_func is set we use that instead of slope_eval for final ranking
        if self.custom_eval_func is not None:
            evaluation = self.custom_eval_func(self, rect)

            # custom eval functions can deny a rect by returning -math.inf
            if evaluation == -math.inf:
                return None, None

        if door_vec is not None:
            height = self.world.world_data.heightmap[door_vec.x, door_vec.y]
        else:
            height = self.world.world_data.get_average_height_in_rect(rect)
        return Plot(rect, door=door_vec, road_id=None, height=height, road_edge=None, name=self.plot_name, critical=self.critical_importance), evaluation

    def commit_plot(self, new_plot: Plot):
        # adds plot to the World plot list and map, basically adding it to the current blueprint
        # this can still be removed later
        self.world.add_misc_plot(new_plot, bulldoze=self.critical_importance)

    def slope_eval_location(self, rect: Rect):
        # preference to be on flat terrain
        flatness_score = -sum_of_rect(rect, self.world.world_data.slope_map) / rect.area
        return flatness_score
