from glm import ivec2

from .world import World


class Agent:
    def __init__(self, world: World):
        self.world = world

    def step(self, n: int) -> None:
        raise NotImplementedError()

    # [margin] must be at least wall_agent.REQUIRED_PLOT_MARGIN. Sadly, it cannot be imported due
    # to circularity.
    def is_in_build_area(self, point: ivec2, margin=10):
        if point.x + margin >= self.world.build_rect.size.x:
            return False

        if point.x - margin < 0:
            return False

        if point.y + margin >= self.world.build_rect.size.y:
            return False

        if point.y - margin < 0:
            return False

        return True
