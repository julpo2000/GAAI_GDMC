import random
from glm import ivec2
from structures.blacksmith.furnace_hut import FurnaceHut
from structures.blacksmith.ore_pile import OrePile
from structures.plot_filler import PlotFiller


class Blacksmith(PlotFiller):
    """ A blacksmith consisting of a furnace and ore and metal blocks. """

    def generate_structures(self, n=20):
        # Always add a furnace
        rect, struct_type = self.generate_furnace()
        self.structures.append( (rect, struct_type) )   

        super().generate_structures(n)


    def generate_furnace(self):
        # x = random.randint(9,11)
        # y = random.randint(9,11)
        size = ivec2(9,9) #ivec2(x,y)
        rect = self.rect_in_area(size)
        return (rect, FurnaceHut())

    def generate_structure(self):
        is_ore = bool(random.getrandbits(1))
        pile = OrePile(is_ore, self.random_ore())
        x = random.randint(2,6)
        y = random.randint(2,6)
        size = ivec2(x,y)
        rect = self.rect_in_area(size)
        return rect, pile

    def random_ore(self):
        ores = ["iron", "gold", "coal"]
        return random.choice(ores)

    
