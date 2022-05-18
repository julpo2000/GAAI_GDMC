import random
from glm import ivec2
from structures.marketplace.market_stall import MarketStall
from structures.plot_filler import PlotFiller


class Marketplace(PlotFiller):
    """ A marketplace filled with stalls. """

    def generate_structure(self):
        x = random.randint(5,8)
        y = x
        while abs(y-x) < 1:
            y = random.randint(5,8) 
        size = ivec2(x,y)
        structure = MarketStall(self.random_wood())

        rect = self.rect_in_area(size)
        return rect, structure


    def random_wood(self):
        woods = ["oak", "dark_oak", "spruce", "birch"]
        return random.choice(woods)