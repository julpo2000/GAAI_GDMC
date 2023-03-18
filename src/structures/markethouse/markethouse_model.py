from math import ceil
from structures.markov.markov_rule import *
from structures.markov.markov_simulator import *
import os
from glm import ivec2, ivec3
from gdpc.editor import Editor
from gdpc.vector_tools import SOUTH, UP, Rect, addY
from gdpc.transform import Transform
import cv2
from gdpc.block import Block


# Determines window patterns
class WindowParams:
    starters: int = 4
    extenders: int = 3
    breakers: int = 0
    mergers: int = 0
    steps: int = 1


# Determines the house shape
class ShapeParams:
    extenders: int = 3
    squarers: int = 5
    protruders: int = 2
    wool_protruders: int = 2
    eroders: int = 1
    fillers: int = 2
    steps: int = 4


# Combined house parameters
class MarkethouseParams:
    # Determines to what scale individual building blocks are scaled up to
    upscaling: int = 4
    window: WindowParams = WindowParams()
    shape: ShapeParams = ShapeParams()


# Builds up a House using a MarkovSimulator and Params within a certain plot size
class MarkethouseModel:
    def __init__(self, plot_size: ivec2, params: MarkethouseParams = MarkethouseParams()):
        self.plot_size = plot_size
        # roof hangs over on all sides
        effective_plot_size = plot_size - ivec2(2,2)
        self.params = params
        sim_x = int(effective_plot_size.x / self.params.upscaling)
        sim_y = int(effective_plot_size.y / self.params.upscaling)
        # The simulation can't place pixels on the borders, so +2 for borders on all sides.
        self.sim_size = ivec2(sim_x + 2, sim_y + 2)


    def house_rules(self, should_halve=False):
        halving = 2 if should_halve else 1 #TODO
        rules = []
        # Extenders
        n = ceil(self.params.shape.extenders / halving)
        for i in range(n):
            rules.append(ShapeExtender())
        # Squarers
        n = ceil(self.params.shape.squarers / halving)
        for i in range(n):
            rules.append(ShapeSquarer())
        # Protruders
        n = ceil(self.params.shape.protruders / halving)
        for i in range(n):
            rules.append(ShapeProtruder())
        # Wool Protruders
        n = 0 if should_halve else self.params.shape.wool_protruders
        for i in range(n):
            rules.append(WoolProtruder())
        # Eroders
        n = ceil(self.params.shape.eroders / halving)
        for i in range(n):
            rules.append(ShapeEroder())
        # Fillers
        n = ceil(self.params.shape.fillers / halving)
        for i in range(n):
            rules.append(ShapeFiller())
        return rules


    def window_agents(self):
        rules = []
        for i in range(self.params.window.starters):
            rules.append(WindowStarter())
        for i in range(self.params.window.extenders):
            rules.append(WindowExtender())
        for i in range(self.params.window.breakers):
            rules.append(WindowBreaker())
        for i in range(self.params.window.mergers):
            rules.append(WindowMerger())
        return rules


    def upscale(self, map: np.ndarray):
        # yes, this needs to be Y,X for some reason
        dsize = (map.shape[1] * self.params.upscaling, map.shape[0] * self.params.upscaling) 
        return cv2.resize(map, dsize=dsize, interpolation=cv2.INTER_NEAREST)


    def trim_map(self, map: np.ndarray):
        for i in range(4):
            while True:
                x = 0
                if np.sum(map[x]) == 0:
                    map = map[1:]
                else:
                    break
            map = np.rot90(map)
        return np.pad(map, pad_width=2)
    

    def add_roof(self, bare_roof: MarkovSimulator) -> MarkovSimulator:
        planked_roof = MarkovSimulator(rules=[RoofPlanker()], map=self.trim_map(self.upscale(bare_roof.map)))
        planked_roof.run(1)
        return self.slab_roof(planked_roof)
    

    def slab_roof(self, roof: MarkovSimulator) -> MarkovSimulator:  #TODO .run(2)
        # Add bottom slabs
        roof.rules= [BottomSlabber()]
        # bottom_slabbed_roof = MarkovSimulator(rules=[BottomSlabber()], map=roof.map)
        roof.run(1)
        # Add top slabs
        roof.rules = [TopSlabber()]
        # top_slabbed_roof = MarkovSimulator(rules=[TopSlabber()], map=bottom_slabbed_roof.map)
        roof.run(1)
        return roof
    

    def build(self):
        house, floor1, floor1_foundation = self.build_first_floor()
        floor2, floor2_foundation = self.build_second_floor(house)
        floor3 = self.build_third_floor(floor2_foundation)
        # Pillars
        floor1 = self.add_pillars(floor1.map)
        floor2 = self.add_pillars(floor2.map)
        floor1_foundation = self.add_pillars(floor1_foundation.map, True)
        floor2_foundation = self.add_pillars(floor2_foundation.map, True)
        # print(floor1_foundation, floor1.map, floor2_foundation.map, floor2.map, floor3.map)
        return floor1_foundation.map, floor1.map, floor2_foundation.map, floor2.map, floor3.map

    def add_pillars(self, map: np.ndarray, include_wall=False):
        rules=[CornerPillarer(), WoolPillarer()]
        if include_wall:
            rules.append(WallPillarer())
        pillar_sim = MarkovSimulator(rules, map)
        pillar_sim.run(1)
        return pillar_sim

    def build_third_floor(self, floor2_foundation):
        floor3_planked = MarkovSimulator(rules=[], map=floor2_foundation.map, new_floor=True, has_center=False)
        floor3_planked.replace_all(3,10)
        floor3_planked.clear_to_air()
        floor3 = self.slab_roof(floor3_planked)
        return floor3

    def build_second_floor(self, house):
        floor2 = MarkovSimulator(rules=self.house_rules(should_halve=True), map=house, new_floor=True)
        floor2.run(ceil(self.params.shape.steps / 2))
        floor2.place_center() # Center might have eroded

        floor2_top_slab = self.add_roof(floor2)
        foundation = copy.deepcopy(floor2_top_slab.map)

        floor2_inner = MarkovSimulator(rules=[Waller()], map=floor2_top_slab.map)
        floor2_inner.run(1)
        floor2 = self.add_windows(floor2_inner)
        floor2_foundation = MarkovSimulator(rules=[RoofRemover()], map=floor2_top_slab.map)
        floor2_foundation.run(1)
        return floor2,floor2_foundation

    def add_windows(self, sim: MarkovSimulator) -> MarkovSimulator:
        # sim.rules = self.window_agents()
        # # windows = MarkovSimulator(rules=self.window_agents(), map=window_ready.map)
        # sim.run(self.params.window.steps)

        sim.rules = [WindowStarter()]
        # windows = MarkovSimulator(rules=self.window_agents(), map=window_ready.map)
        sim.run(10)
        sim.rules = [WindowExtender()]
        sim.run(1)

        return sim

    def hollow_room(self, sim: MarkovSimulator) -> MarkovSimulator:
        sim.rules = [Waller()]
        sim.run(1)
        return sim

    def place_door(self, map: np.ndarray) -> None:
        first_wall = None
        last_wall = None
        for x in range(map.shape[0]):
            for y in range(map.shape[1]):
                block = map[x,y]
                if first_wall is None:
                    if block == 1:
                        first_wall = y
                else:
                    if block != 1:
                        last_wall = y - 1
                        break 
            if first_wall is not None:
                # wall found
                break
        random_door_pos = random.randint(first_wall+1, last_wall-1) # leave space around door
        map[x,random_door_pos] = int(5)


    def build_first_floor(self):
        house = MarkovSimulator(n=self.sim_size, rules=self.house_rules())
        house.run(self.params.shape.steps)
        house.place_center() # Center might have eroded

        foundation = copy.deepcopy(house.map)
        small_scale_house = copy.deepcopy(house.map)

        
        house.map = self.upscale(house.map)
        house = self.hollow_room(house)

        house.map = self.trim_map(house.map)
        self.place_door(house.map)

        floor1 = self.add_windows(house)
        # new sim needed
        floor1_foundation = MarkovSimulator(rules=None, map=self.trim_map(self.upscale(foundation)))
        floor1_foundation.replace_all(14, 0)
        return small_scale_house,floor1,floor1_foundation
