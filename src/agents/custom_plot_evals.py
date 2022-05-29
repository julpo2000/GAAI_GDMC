import math

from agents.misc_buildings_plot_agent import MiscBuildingsPlotAgent
from mc.vectorUtil import Rect, l1Distance, sum_of_rect


# custom evaluation functions for more fine-tuned control in plot placement for plots that are not attached to roads
# used by misc_building_plot_agent.py
# you can deny a rect by returning -math.inf

def watchtower_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    # try to build it far away from other towers
    score = 0
    for plot in self.world.misc_plots:
        if plot.name == "watchtower":
            distance = l1Distance(rect.middle, plot.rect.middle)

            # never build a tower within 100 blocks of another one
            if distance < 100:
                return -math.inf

            score += distance

    # watchtowers like being on hills
    score += 20 * self.world.world_data.get_average_height_in_rect(rect)
    return score


def decorative_tree_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    # only allow decorative trees within 15 tiles of a house plot
    for plot in self.world.plots:
        distance = l1Distance(rect.middle, plot.rect.middle)
        if distance < 15:
            return -distance

    return -math.inf


def church_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    road_point = self.world.find_closest_road_point(rect.middle)
    distance = min([l1Distance(road_point, point) for point in rect.corners])
    if distance > 15:
        return -math.inf

    return -self.slope_eval_location(rect)


def place_close_to_own_kind_eval(self: MiscBuildingsPlotAgent, rect: Rect):
    min_dist = min([-100] + [l1Distance(rect.middle, plot.rect.middle) for plot in self.world.misc_plots if plot.name is self.plot_name])

    return -min_dist
