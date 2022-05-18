import random
from glm import ivec2
from structures.plot_filler import PlotFiller
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw


class Sawmill(PlotFiller):
    """ A sawmill consisting of saws and storage. """

    def generate_structure(self):
        if random.random() < 0.5:
            length = random.randint(4,7)
            size = ivec2(length,3)
            structure = (size, Saw(self.random_wood()))
        else:
            length = random.randint(4,10)
            width = random.randint(3,6)
            size = ivec2(length,width)
            structure = (size, BindedLogs(self.random_wood()))

        rect = self.rect_in_area(size)
        return rect, structure[1]


    def random_wood(self):
        woods = ["oak", "dark_oak", "spruce", "birch"]
        return random.choice(woods)