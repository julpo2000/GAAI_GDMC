from typing import Callable, List, Optional
from dataclasses import dataclass
import math
import random
from copy import deepcopy
from operator import itemgetter
from glm import ivec2
import numpy as np
from scipy.ndimage import binary_dilation

from mc.map_matrix import NormalMappedMatrix
from gdpc.vector_tools import Rect, l1Distance
from mc.legacy_functions import rect_slice, sum_of_rect, find_rectangles_in_array

from agents.agent import Agent
from .wall_agent import WALL_REQUIRED_PLOT_MARGIN
from .plot import Plot


@dataclass(frozen=True)
class MiscPlotSettings:
    name:          str
    size:          ivec2

    start_step:    int = 0
    every_n_steps: int = 1
    max_plots:     int = math.inf

    edge_margin:              int   = 0
    water_only:               bool  = False
    inside_wall_only:         bool  = False
    outside_wall_only:        bool  = False
    flat_only:                bool  = False
    road_horizontal_only:     bool  = False
    road_vertical_only:       bool  = False
    max_distance_from_road:   int   = 1000
    max_slope:                float = math.inf
    distance_to_own_kind_min: Optional[int] = None
    distance_to_own_kind_max: Optional[int] = None

    road_distance_weight:        Optional[float] = None
    slope_weight:                Optional[float] = -1.0
    distance_to_own_kind_weight: Optional[float] = None
    custom_eval_func:            Optional[Callable[['MiscPlotAgent', Rect], float]] = None # TODO: If we need it, we could also support a list of eval funcs
    min_total_eval:              float = -math.inf

    critically_important: bool = False

    doorX: Optional[int] = None
    doorY: Optional[int] = None

    def __post_init__(self):
        assert self.doorX is None or self.doorY is None, "Cannot specify both doorX and doorY!"


class MiscPlotAgent(Agent):
    def __init__(self, world, wall_step: int, settings: MiscPlotSettings):
        super().__init__(world)
        self.wall_step = wall_step
        self.settings  = settings


    def step(self, n):
        settings = self.settings

        # only try to find plot on appropriate step numbers (used to delay generation of certain features)
        if n % settings.every_n_steps != 0 or n < settings.start_step:
            return

        # never build more than the max allowed
        current_amount = len([x for x in self.world.misc_plots if x.name == settings.name])
        if current_amount >= settings.max_plots:
            return

        # generate a map of areas that are already build up
        non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)
        non_buildable_area.map = deepcopy(self.world.plot_map.map)
        non_buildable_area.map += self.world.road_map.map
        non_buildable_area.map += self.world.wall_map.map
        non_buildable_area.map += self.world.water_plot_map.map
        non_buildable_area.map += self.world.world_data.structure_map

        # critical important building can bulldoze other plots
        if settings.critically_important:
            non_buildable_area.map -= self.world.plot_map.map

        # Only build around roads (also saves a lot of time on large maps)
        # This check is rather coarse for non-square plots. We do a finer-grained test later on.
        area_to_check = binary_dilation(self.world.road_map.map, iterations=settings.max_distance_from_road + max(settings.size))

        # either build on land only or on water only
        if not settings.water_only:
            non_buildable_area.map += self.world.world_data.water_map
            buildable_area = np.clip(area_to_check - np.clip(non_buildable_area.map, 0, 1), 0, 1)
        else:
            area_to_check = area_to_check.astype(int) * self.world.world_data.water_map
            buildable_area = np.clip(area_to_check - non_buildable_area.map, 0, 1)

        # either build inside or outside walled-off area
        if settings.inside_wall_only:
            buildable_area *= self.world.walled_in_map.map
        if settings.outside_wall_only:
            buildable_area *= (1 - self.world.walled_in_map.map)

        # stay enough squares away from the edge with everything
        edge_margin = settings.edge_margin if n > self.wall_step else max(WALL_REQUIRED_PLOT_MARGIN, settings.edge_margin)
        if edge_margin > 0:
            edge_guard = np.zeros_like(buildable_area)
            edge_guard[edge_margin:-edge_margin, edge_margin:-edge_margin] = 1
            buildable_area *= edge_guard

        # don't allow any slope greater than 0.15 in the plot, even if the rest is flat
        if settings.flat_only:
            small_slope_area = np.clip(deepcopy(self.world.world_data.slope_map), 0, 0.9)
            small_slope_area[small_slope_area < 0.15] = 1
            small_slope_area[small_slope_area < 1] = 0
            buildable_area *= small_slope_area.astype(int)

        # find all possible rects, also all rotated rects if it is not a square
        possible_rects = find_rectangles_in_array(buildable_area, exact_size=settings.size)
        if settings.size != settings.size.yx:
            possible_rects += find_rectangles_in_array(buildable_area, exact_size=settings.size.yx)

        # no possible placements for this rect size with these requirements
        if len(possible_rects) < 1:
            print(f"no spots for {settings.name} left")
            return

        # Create map used for the fine-grained road closeness test
        close_to_road_map = binary_dilation(self.world.road_map.map, iterations=settings.max_distance_from_road).astype(int)

        # Try to find a good plot
        options = []
        door_offsets = [None]
        if settings.doorX is not None:
            door_offsets = [ivec2(settings.doorX, 0), ivec2(settings.doorX, settings.size.y-1)]
        elif settings.doorY is not None:
            door_offsets = [ivec2(0, settings.doorY), ivec2(settings.size.x-1, settings.doorY)]
        for door_offset in door_offsets:
            if not settings.critically_important:
                # try 100 times
                for i in range(100):
                    new_plot, evaluation = self.find_plot(possible_rects, close_to_road_map, door_offset=door_offset)
                    if new_plot:
                        options.append((new_plot, evaluation))
            else:
                # trying all rects...
                print(f"trying all {len(possible_rects)} possible rects to build {settings.name}")
                i = 0
                for rect in possible_rects:
                    i += 1
                    if i % 2500 == 0:
                        print(i)
                    new_plot, evaluation = self.find_plot(possible_rects, close_to_road_map, rect=rect, door_offset=door_offset)
                    if new_plot:
                        options.append((new_plot, evaluation))

        # no plot was found
        if len(options) == 0:
            print(f"was unable to find new {settings.name} plot")
            return

        # only use the best found plot, eval is done based on slope_score or with custom_eval_func
        (best_plot, best_eval) = max(options, key=itemgetter(1))
        best_plot.year_built = self.world.start_year + n
        self.commit_plot(best_plot)


    def find_plot(self, possible_rects: List[Rect], close_to_road_map: np.ndarray, rect: Optional[Rect] = None, door_offset: Optional[ivec2] = None):
        settings = self.settings

        # evaluate random plot
        if rect is None:
            rect = random.choice(possible_rects)

        door_vec = None
        if door_offset is not None:
            # Account for transposed rects
            real_door_offset: ivec2 = door_offset if rect.size.x == settings.size.x else door_offset.yx
            door_vec = rect.offset + real_door_offset

        # Fine-grained test for closeness to a road
        test_rect = Rect(door_vec, ivec2(1,1)) if door_vec is not None else rect
        if np.sum(rect_slice(close_to_road_map, test_rect)) == 0:
            return None, None

        # Horiontal/vertical to road test
        if settings.road_horizontal_only and not self.world.is_rect_horizontal_to_road(rect): return None, None
        if settings.road_vertical_only   and not self.world.is_rect_vertical_to_road(rect):   return None, None

        evaluation = self.evaluate_rect(rect)
        if evaluation == -math.inf or evaluation < settings.min_total_eval:
            return None, None

        if door_vec is not None:
            height = self.world.world_data.heightmap[door_vec.x, door_vec.y]
        else:
            height = self.world.world_data.get_average_height_in_rect(rect)

        return Plot(rect, door=door_vec, road_id=None, height=height, road_edge=None, name=settings.name, critical=settings.critically_important), evaluation


    def commit_plot(self, new_plot: Plot):
        # new_plot.generate_family_name() # <- NOTE: Enable this if we need family names for misc plots (costs some performance)
        # adds plot to the World plot list and map, basically adding it to the current blueprint
        # this can still be removed later
        self.world.add_misc_plot(new_plot, bulldoze=self.settings.critically_important)


    def get_average_slope(self, rect: Rect) -> float:
        return sum_of_rect(rect, self.world.world_data.slope_map) / rect.area


    def evaluate_rect(self, rect: Rect):
        """ Returns the evaluation score of [rect] """
        settings = self.settings

        score = 0.0

        if settings.custom_eval_func is not None:
            custom_score = settings.custom_eval_func(self, rect)
            if custom_score == -math.inf: return -math.inf
            score += custom_score

        slope = self.get_average_slope(rect)
        if slope > settings.max_slope:
            return -math.inf

        if settings.road_distance_weight is not None:
            point_a, point_b = self.world.find_road_point_closest_to_rect(rect)
            score += settings.road_distance_weight * l1Distance(point_a, point_b)

        if settings.slope_weight is not None:
            score += settings.slope_weight * slope

        if settings.distance_to_own_kind_min is not None or settings.distance_to_own_kind_max is not None or settings.distance_to_own_kind_weight is not None:
            distances = [l1Distance(rect.middle, plot.rect.middle) for plot in self.world.misc_plots if plot.name is settings.name]
            if distances:
                distance = min(distances)
                if (
                    (settings.distance_to_own_kind_min is not None and distance < settings.distance_to_own_kind_min) or
                    (settings.distance_to_own_kind_max is not None and distance > settings.distance_to_own_kind_max)
                ):
                    return -math.inf
                if settings.distance_to_own_kind_weight is not None:
                    score += settings.distance_to_own_kind_weight * distance

        # TODO: Consider closeness of height at door position to average height

        return score
