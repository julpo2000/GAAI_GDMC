import random
from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect

from util.polar_coords import PolarCoords
from .agent import Agent
from util.range import Range


class PlotAgent(Agent):
    def __init__(self, world, plot_size: Range, minimum_road_dist: int, search_radius: Range):
        super().__init__(world)
        self.plot_size = plot_size
        self.minimum_road_dist = minimum_road_dist
        self.plots = []
        self.search_radius = search_radius


    def step(self) -> None:
        new_plot = self.random_plot()
        if self.collides(new_plot):
            return
        if not self.is_serviced(new_plot):
            return

        self.commit_plot(new_plot)


    def random_plot(self):
        plot_size_x = random.randint(self.plot_size.min, self.plot_size.max)
        plot_size_y = random.randint(self.plot_size.min, self.plot_size.max)
        plot_size = ivec2(plot_size_x, plot_size_y)
        plot_center = self.random_start_point()
        plot_start = plot_center - plot_size / 2
        return Rect(plot_start, plot_size)


    def random_start_point(self) -> ivec2:
        random_road = random.choice(self.world.road_agents).nodes
        random_node = random.choice(random_road)
        theta = np.random.uniform()
        r = random.randint(self.search_radius.min, self.search_radius.max)
        point = random_node + ivec2(PolarCoords(r, theta).to_cartesian())
        return point


    def collides(self, new_plot):
        sum = 0
        sum += self.world.plot_map.get_rect_sum(new_plot)
        sum += self.world.road_map.get_rect_sum(new_plot)
        return sum > 0


    def is_serviced(self, new_plot):
        return self.world.road_map.rect_dist_to_non_zero(new_plot, self.minimum_road_dist) <= self.minimum_road_dist

    def commit_plot(self, new_plot):
        self.plots.append(new_plot)
        self.world.plot_map.set_rect(new_plot, 1)



        
        