from typing import List

from util.util import eprint
from .agent import Agent


class AgentSimulator:
    def __init__(self, agents: List[Agent], connector_agent: Agent = None):
        self.agents = agents
        self.connector_agent = connector_agent

    def run(self, n_steps: int):
        for i in range(n_steps):
            eprint(f"step {i}")
            for agent in self.agents:
                agent.step()

            if self.connector_agent and i % 5 == 0:
                self.connector_agent.step()
