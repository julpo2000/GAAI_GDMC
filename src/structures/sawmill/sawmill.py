import random
from glm import ivec2

from structures.util import get_random_wood_type
from structures.plot_filler import PlotFiller
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw


class Sawmill(PlotFiller):
    """ A sawmill consisting of saws and storage. """

    def generate_structure(self):
        if random.random() < 0.5:
            length = random.randint(4,7)
            size = ivec2(length,3)
            structure = (size, Saw(get_random_wood_type(self.world_data)))
        else:
            length = random.randint(4,10)
            width = random.randint(3,6)
            size = ivec2(length,width)
            structure = (size, BindedLogs(get_random_wood_type(self.world_data)))

        rect = self.rect_in_area(size)
        return rect, structure[1]
