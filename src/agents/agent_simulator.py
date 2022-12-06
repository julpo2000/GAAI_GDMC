from typing import List

from util.util import eprint
from .agent import Agent

import numpy as np

class AgentSimulator:
    def __init__(self, agents: List[Agent]):
        self.agents = agents

    def run(self, n_steps: int, make_gif=False):

        for i in range(n_steps):

            if make_gif:
                blueprint = plot_city_blueprint(self.agents[0].world)
                np.save("build_GIF/data/blueprint_test" + str(i) + ".npy", blueprint)

            eprint(f"step {i}")
            for agent in self.agents:
                agent.step(i)


def plot_city_blueprint(world):
    blueprint = np.ones_like(world.plot_map.map, dtype=np.float64)

    blueprint += world.world_data.slope_map * 3
    blueprint -= world.world_data.water_map * 2
    blueprint += world.road_map.map * 7
    blueprint += world.plot_map.map * 4
    blueprint += world.wall_map.map * 10
    blueprint = np.clip(blueprint, 0, 13)
    return blueprint
