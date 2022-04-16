from agent import Agent


class AgentSimulator:
    

    def __init__(self, agents: list[Agent]):
        self.agents = agents


    def run(self, n_steps: int):
        for i in range(n_steps):
            print(f"step {i}")
            for agent in self.agents:
                agent.step()


