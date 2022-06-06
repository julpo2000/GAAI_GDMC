from math import ceil
from structures.cell_house.cell_kernels import *
from structures.cell_house.cell_simulator import *
import os
from glm import ivec2, ivec3
from mc.interface import Interface, getBuildArea
from mc.vectorUtil import FORWARD, UP, Rect, Transform, addY
import cv2
from mc.block import Block


# Determines window patterns
class CellWindowParams:
    starters: int = 4
    extenders: int = 3
    breakers: int = 2
    mergers: int = 1
    steps: int = 5


# Determines the house shape
class CellShapeParams:
    extenders: int = 3
    squarers: int = 5
    protruders: int = 2
    wool_protruders: int = 2
    eroders: int = 1
    fillers: int = 2
    steps: int = 4


# Combined Cell house parameters
class CellParams:
    # Determines to what scale individual building blocks are scaled up to
    upscaling: int = 4
    window: CellWindowParams = CellWindowParams()
    shape: CellShapeParams = CellShapeParams()


# Builds up a CellHouse using a CellSimulator and CellParams within a certain plot size
class CellHouseModel:
    def __init__(self, plot_size: ivec2, params: CellParams = CellParams()):
        self.plot_size = plot_size
        # roof hangs over on all sides
        effective_plot_size = plot_size - ivec2(2,2)
        self.params = params
        sim_x = int(effective_plot_size.x / self.params.upscaling)
        sim_y = int(effective_plot_size.y / self.params.upscaling)
        # The simulation can't place pixels on the borders, so +2 for borders on all sides.
        self.sim_size = ivec2(sim_x + 2, sim_y + 2)


    def house_agents(self, should_halve=False):
        halving = 2 if should_halve else 1 #TODO
        agents = []
        # Extenders
        n = ceil(self.params.shape.extenders / halving)
        for i in range(n):
            agents.append(ShapeExtender())
        # Squarers
        n = ceil(self.params.shape.squarers / halving)
        for i in range(n):
            agents.append(ShapeSquarer())
        # Protruders
        n = ceil(self.params.shape.protruders / halving)
        for i in range(n):
            agents.append(ShapeProtruder())
        # Wool Protruders
        n = 0 if should_halve else self.params.shape.wool_protruders
        for i in range(n):
            agents.append(WoolProtruder())
        # Eroders
        n = ceil(self.params.shape.eroders / halving)
        for i in range(n):
            agents.append(ShapeEroder())
        # Fillers
        n = ceil(self.params.shape.fillers / halving)
        for i in range(n):
            agents.append(ShapeFiller())
        return agents


    def window_agents(self):
        agents = []
        for i in range(self.params.window.starters):
            agents.append(WindowStarter())
        for i in range(self.params.window.extenders):
            agents.append(WindowExtender())
        for i in range(self.params.window.breakers):
            agents.append(WindowBreaker())
        for i in range(self.params.window.mergers):
            agents.append(WindowMerger())
        return agents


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
    

    def add_roof(self, bare_roof: CellSimulator) -> CellSimulator:
        planked_roof = CellSimulator(agents=[RoofPlanker()], map=self.trim_map(self.upscale(bare_roof.map)))
        planked_roof.run(1)
        return self.slab_roof(planked_roof)
    

    def slab_roof(self, roof: CellSimulator) -> CellSimulator:  #TODO .run(2)
        # Add bottom slabs
        roof.agents= [BottomSlabber()]
        # bottom_slabbed_roof = CellSimulator(agents=[BottomSlabber()], map=roof.map)
        roof.run(1)
        # Add top slabs
        roof.agents = [TopSlabber()]
        # top_slabbed_roof = CellSimulator(agents=[TopSlabber()], map=bottom_slabbed_roof.map)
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
        agents=[CornerPillarer(), WoolPillarer()]
        if include_wall:
            agents.append(WallPillarer())
        pillar_sim = CellSimulator(agents, map)
        pillar_sim.run(1)
        return pillar_sim

    def build_third_floor(self, floor2_foundation):
        floor3_planked = CellSimulator(agents=[RoofPlanker()], map=floor2_foundation.map, new_floor=True, has_center=False)
        floor3_planked.run(1)
        floor3 = self.slab_roof(floor3_planked)
        return floor3

    def build_second_floor(self, house):
        floor2 = CellSimulator(agents=self.house_agents(should_halve=True), map=house, new_floor=True)
        floor2.run(ceil(self.params.shape.steps / 2))
        floor2.place_center() # Center might have eroded

        floor2_top_slab = self.add_roof(floor2)
        foundation = copy.deepcopy(floor2_top_slab.map)

        floor2_inner = CellSimulator(agents=[Waller()], map=floor2_top_slab.map)
        floor2_inner.run(1)
        floor2 = self.add_windows(floor2_inner)
        floor2_foundation = CellSimulator(agents=[RoofRemover()], map=floor2_top_slab.map)
        floor2_foundation.run(1)
        return floor2,floor2_foundation

    def add_windows(self, sim: CellSimulator) -> CellSimulator:
        sim.agents = self.window_agents()
        # windows = CellSimulator(agents=self.window_agents(), map=window_ready.map)
        sim.run(self.params.window.steps)
        return sim

    def hollow_room(self, sim: CellSimulator) -> CellSimulator:
        sim.agents = [Waller()]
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
        map[x,random_door_pos] = int(Cell.DOOR)


    def build_first_floor(self):
        house = CellSimulator(n=self.sim_size, agents=self.house_agents())
        house.run(self.params.shape.steps)
        house.place_center() # Center might have eroded
        # house.agents = [WoolProtruder()]
        # house.run(1)

        foundation = copy.deepcopy(house.map)
        small_scale_house = copy.deepcopy(house.map)

        
        house.map = self.upscale(house.map)
        house = self.hollow_room(house)

        # house.agents = [DoorPlacer()]
        house.map = self.trim_map(house.map)
        self.place_door(house.map)

        floor1 = self.add_windows(house)
        # new sim needed
        floor1_foundation = CellSimulator(agents=None, map=self.trim_map(self.upscale(foundation)))
        floor1_foundation.replace_all(Cell.WOOL, 0)
        return small_scale_house,floor1,floor1_foundation
