import math

from agents.misc_buildings_plot_agent import MiscBuildingsPlotAgent
from mc.vectorUtil import Rect, l1Distance, distance


# custom evaluation functions for more fine-tuned control in plot placement for plots that are not attached to roads
# used by misc_building_plot_agent.py
# you can deny a rect by returning -math.inf


def ensure_horizontal_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    if not self.world.is_rect_horizontal_to_road(rect):
        return -math.inf
    return self.slope_eval_location(rect)


def ensure_vertical_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    if not self.world.is_rect_vertical_to_road(rect):
        return -math.inf
    return self.slope_eval_location(rect)


def watchtower_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    # try to build it far away from other towers
    score = 0
    for plot in self.world.misc_plots:
        if plot.name == "watchtower":
            distance1 = distance(rect.middle, plot.rect.middle)

            # never build a tower within 100 blocks of another one
            if distance1 < 100:
                return -math.inf

            score += distance1

    # watchtowers like being on hills
    score += 20 * self.world.world_data.get_average_height_in_rect(rect)
    return score


def decorative_tree_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    # only allow decorative trees within 15 tiles of a house plot
    for plot in self.world.plots:
        distance1 = distance(rect.middle, plot.rect.middle)
        if distance1 < 15:
            return -distance1

    return -math.inf


def place_close_to_own_kind_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    min_dist = min([-100] + [l1Distance(rect.middle, plot.rect.middle) for plot in self.world.misc_plots if plot.name is self.plot_name])
    return -min_dist


def extra_lantern_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    for plot in self.world.misc_plots:
        if plot.name == self.plot_name:
            # never build a lantern within 30 blocks of another one
            if distance(rect.middle, plot.rect.middle) < 30:
                return -math.inf

    # only build these lanterns more than 10 blocks away from roads
    road_point = self.world.find_closest_road_point(rect.middle)
    distance1 = min([l1Distance(road_point, point) for point in rect.corners])
    if distance1 < 10:
        return -math.inf

    # only allow decorative lanterns within 25 tiles of a house plot
    for plot in self.world.plots:
        distance1 = distance(rect.middle, plot.rect.middle)
        if distance1 < 25:
            return -distance1

    return -math.inf
