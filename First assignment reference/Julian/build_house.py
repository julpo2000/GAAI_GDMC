#! /usr/bin/python3
from math import floor
import random
from statistics import median
from tracemalloc import start
from unittest import TextTestRunner
from xml.etree.ElementPath import find

import interfaceUtils
import mapUtils
from worldLoader import WorldSlice
import numpy as np

# Do we send blocks in batches to speed up the generation process? 
USE_BATCHING = False # might crash game if true

# x position, z position, x size, z size
area = (0, 0, 128, 128)  # default build area

# see if a build area has been specified
# you can set a build area in minecraft using the /setbuildarea command
buildArea = interfaceUtils.requestBuildArea()
if buildArea != -1:
    x1 = buildArea["xFrom"]
    z1 = buildArea["zFrom"]
    x2 = buildArea["xTo"]
    z2 = buildArea["zTo"]
    # print(buildArea)
    area = (x1, z1, x2 - x1, z2 - z1)

class Blockpalette:
    def __init__(self):
        pass

    def select_and_fill_palette(self):
        #order: floor, walls, corners, roof, door
        palette_options = [
        ["cobblestone", "oak_planks", "oak_log", "brick", "oak_door", "glass_pane"],
        ["birch_planks", "oak_planks", "oak_log", "stone_brick", "oak_door", "white_stained_glass_pane"],
        ["spruce_planks", "stone_bricks", "dark_oak_log", "brick", "dark_oak_door", "gray_stained_glass_pane"],
        ["black_concrete", "bricks", "bricks", "nether_brick","dark_oak_door", "black_stained_glass_pane"]
        ]

        selection = random.randrange(len(palette_options))
        self.floor = palette_options[selection][0]
        self.wall = palette_options[selection][1]
        self.corner = palette_options[selection][2]
        self.roof = palette_options[selection][3]
        self.door = palette_options[selection][4]
        self.window = palette_options[selection][5]
        

class House:
    def __init__(self):
        self.size_x = random.randrange(5, 16)
        self.size_z = int(min(16, max(np.random.normal(loc=self.size_x, scale=4), 5))) # normal distribution with mean= size_x and between 5 and 16
        # houses will be build facing east. 5his is towards positive x
        self.odd_length = bool((self.size_x ) % 2)
        self.odd_width = bool((self.size_z) % 2)
        
        self.n_stories = random.randrange(2, 4)
        self.story_size = 4
        self.blockpalette = Blockpalette()
        self.blockpalette.select_and_fill_palette()

        # get details about windows
        self.window_height= random.randrange(1, 4)
        if(self.size_x < 8):
            self.window_pillars_x = 0
        else:
            self.window_pillars_x = random.randrange(0, int(self.size_x/4))
        
        if(self.size_z < 8):
            self.window_pillars_z = 0
        else:
            self.window_pillars_z = random.randrange(0, int(self.size_z/4))


    # find random location. The location of the door is chosen since this requires the most realistic integration with the terain.
    def get_door_location(self, n_tries):
        for i in range(n_tries):
            # print how many tries are used every 1000 tries
            if(i != 0 and i % 1000 == 0):
                print("No suitable location was found after", i, "tries.", n_tries-i, "tries remaining.")
            
            # get random coordinate within location
            x = area[0] + random.randrange(0, area[2]-self.size_x)
            z = area[1] + random.randrange(0, area[3]-self.size_z)
            y = find_lowest(x,z)

            # get area of house
            x_low = x
            x_high = x+self.size_x
            # if the width is even, the door location is the right door.
            if(self.odd_width):
                z_low = z - int(self.size_z/2)
                z_high = z + int(self.size_z/2) + 1
            else:
                z_low = z - int(self.size_z/2)
                z_high = z + int(self.size_z/2)

            still_suitable = True

            # check if the door location is suitable
            if(self.odd_width):
                # check if we can stand in front of the door
                if(interfaceUtils.getBlock(x -1, y-1, z) == "minecraft:air"):
                    still_suitable = False
                    continue

                # check if there are no obstructing blocks in a 3x3 area infront of the door
                for x_temp in range(3):
                    for z_temp in range(3):
                        for y_temp in range(3):
                            block = interfaceUtils.getBlock(x-x_temp, y + y_temp, z-1 + z_temp)
                            if(block != "minecraft:air" and block != "minecraft:grass"):
                                still_suitable = False
                                break

            else:
                # check if we can stand in front of the door
                if(interfaceUtils.getBlock(x -1, y-1, z) == "minecraft:air"):
                    still_suitable = False
                    continue
                if(interfaceUtils.getBlock(x -1, y-1, z-1) == "minecraft:air"):
                    still_suitable = False
                    continue
                
                # check if there are no obstructing blocks in a 3x4 area infront of the door
                for x_temp in range(3):
                    for z_temp in range(4):
                        for y_temp in range(3):
                            block = interfaceUtils.getBlock(x-x_temp, y + y_temp, z-2 + z_temp, )
                            if(block != "minecraft:air" and block != "minecraft:grass"):
                                still_suitable = False
                                break      
            #print("door check complete")

            # check if the entire house will not have water underneath it by checking the corners
            if(interfaceUtils.getBlock(x_low, 62, z_low) == "minecraft:water"):
                still_suitable = False
                continue
            if(interfaceUtils.getBlock(x_high, 62, z_low) == "minecraft:water"):
                still_suitable = False
                continue
            if(interfaceUtils.getBlock(x_low, 62, z_high) == "minecraft:water"):
                still_suitable = False
                continue
            if(interfaceUtils.getBlock(x_high, 62, z_high) == "minecraft:water"):
                still_suitable = False
                continue

            if(not still_suitable):
                continue
            
            # location found
            self.door_x = x
            self.door_y = y
            self.door_z = z
            self.x_low = x_low
            self.x_high = x_high
            self.z_low = z_low
            self.z_high = z_high
            return  

        # nothing found
        print("No suitable location found in", i, "tries. Chose another buildarea or increase the number of tries")
            
    def build_house(self, teleport=False):
        if(teleport):
            interfaceUtils.runCommand("tp @a " + str(self.door_x) + " " + str(self.door_y) + " " + str(self.door_z))

        """Build a small house."""
        # get number of basements
        self.basement()

  
        # build stories from bottom to top        
        self.build_highest_story_with_roof(self.door_y -1 + (self.n_stories-1)*self.story_size)
        for i in reversed(range(self.n_stories-1)):
            floor_y = self.door_y -1 + i*self.story_size
            self.build_single_story(floor_y, True)

        for i in range(self.n_basements):
            floor_y = self.door_y -1 - (i+1)*self.story_size
            self.build_single_story(floor_y, False)

        self.build_door()

    # calculate number of basements
    def basement(self):
        # find lowest block in area
        # only check the corners to save time
        lowest_height = self.door_y -1
        for x in [self.x_low, self.x_high]:
            for z in [self.z_low, self.z_high]:
                temp_lowest = find_lowest(x, z)
                if(temp_lowest < lowest_height):
                    lowest_height = temp_lowest
        
        
        # calculate number of basements
        self.n_basements = int(np.ceil(((self.door_y -1)-lowest_height) / self.story_size))
        self.n_stories = max(2, self.n_stories-self.n_basements)
        return

    def build_door(self):
        # door
        if(self.odd_width):
            setBlock(self.door_x, self.door_y, self.door_z, self.blockpalette.door +"[half=lower, facing=east]")
            setBlock(self.door_x, self.door_y+1, self.door_z, self.blockpalette.door +"[half=upper, facing=east]")
        else:
            setBlock(self.door_x, self.door_y, self.door_z, self.blockpalette.door +"[half=lower, facing=east, hinge=right]")
            setBlock(self.door_x, self.door_y+1, self.door_z, self.blockpalette.door +"[half=upper, facing=east, hinge=right]")
            setBlock(self.door_x, self.door_y, self.door_z-1, self.blockpalette.door +"[half=lower, facing=east, hinge=left]")
            setBlock(self.door_x, self.door_y+1, self.door_z-1, self.blockpalette.door +"[half=upper, facing=east, hinge=left]")
    
    def build_single_story(self, floor_y, needs_windows):
        is_ground_floor = bool(self.door_y-1 == floor_y)
        # clear interior
        for y in range(floor_y, floor_y+self.story_size):
            for x in range(self.x_low + 1, self.x_high - 1):
                for z in range(self.z_low + 1, self.z_high - 1):
                    setBlock(x, y, z, "air")
        # build floor
        for x in range(self.x_low, self.x_high):
            for z in range(self.z_low, self.z_high):
                    setBlock(x, floor_y, z, self.blockpalette.floor)
        # build walls
        # walls
        for y in range(floor_y, floor_y+self.story_size):
            for x in range(self.x_low + 1, self.x_high - 1):
                setBlock(x, y, self.z_low, self.blockpalette.wall)
                setBlock(x, y, self.z_high - 1, self.blockpalette.wall)
            for z in range(self.z_low + 1, self.z_high - 1):
                setBlock(self.x_low, y, z, self.blockpalette.wall)
                setBlock(self.x_high - 1, y, z, self.blockpalette.wall)

        # corners
        for dx in range(2):
            for dz in range(2):
                x = self.x_low + dx * (self.x_high - self.x_low - 1)
                z = self.z_low + dz * (self.z_high - self.z_low - 1)
                for y in range(floor_y, floor_y+self.story_size):
                    setBlock(x, y, z, self.blockpalette.corner)
        
        if(self.size_x > 6 and self.size_z > 7):
            self.interior(floor_y)  

        # windows
        # basements don't need windows
        if(needs_windows):
            # start from the bottom for height of 3. start from 2 for other heights
            start_y = min(2, 4-self.window_height)
            pillar_distance_x = int((self.x_high - 2 - self.x_low - 2 )/ (self.window_pillars_x + 1))
            pillar_distance_z = int((self.z_high - 2 - self.z_low - 2 )/ (self.window_pillars_z + 1))
            # create windows
            for y in range(floor_y+start_y, floor_y+start_y+self.window_height):
                for x in range(self.x_low + 2, self.x_high - 2):
                    setBlock(x, y, self.z_low, self.blockpalette.window)
                    setBlock(x, y, self.z_high - 1, self.blockpalette.window)
                for z in range(self.z_low + 2, self.z_high - 2):
                    if(not is_ground_floor):
                        setBlock(self.x_low, y, z, self.blockpalette.window)
                    setBlock(self.x_high - 1, y, z, self.blockpalette.window)

                # create pillars
                for i in range(self.window_pillars_x):
                    setBlock(self.x_low + 2 + pillar_distance_x*(i+1), y, self.z_low, self.blockpalette.wall)
                    setBlock(self.x_low + 2 + pillar_distance_x*(i+1), y, self.z_high - 1, self.blockpalette.wall)
                for i in range(self.window_pillars_z):
                    if(not is_ground_floor):
                        setBlock(self.x_low, y, self.z_low + 2 + pillar_distance_z*(i+1), self.blockpalette.wall)
                    setBlock(self.x_high - 1, y, self.z_low + 2 + pillar_distance_z*(i+1), self.blockpalette.wall)

        # build ladder in the middle. Placed on corner block
        middle_x = int(np.average([self.x_high, self.x_low]))
        middle_z = int(np.average([self.z_high, self.z_low]))
        # ladder is placed into the roof above
        for y in range(floor_y+1, floor_y+self.story_size+1):
            setBlock(middle_x, y, middle_z, self.blockpalette.corner)
            setBlock(middle_x-1, y, middle_z, "ladder[facing=west]")
            if(y == floor_y+2):
                setBlock(middle_x+1, y, middle_z, "wall_torch[facing=east]")     

    def build_highest_story_with_roof(self, floor_y):
        # clear interior
        for y in range(floor_y, floor_y+self.story_size):
            for x in range(self.x_low + 1, self.x_high - 1):
                for z in range(self.z_low + 1, self.z_high - 1):
                    setBlock(x, y, z, "air")
        # build floor
        for x in range(self.x_low, self.x_high):
            for z in range(self.z_low, self.z_high):
                    setBlock(x, floor_y, z, self.blockpalette.floor)
        # build walls
        # walls
        for y in range(floor_y, floor_y+self.story_size):
            for x in range(self.x_low + 1, self.x_high - 1):
                setBlock(x, y, self.z_low, self.blockpalette.wall)
                setBlock(x, y, self.z_high - 1, self.blockpalette.wall)
            for z in range(self.z_low + 1, self.z_high - 1):
                setBlock(self.x_low, y, z, self.blockpalette.wall)
                setBlock(self.x_high - 1, y, z, self.blockpalette.wall)

        # corners
        for dx in range(2):
            for dz in range(2):
                x = self.x_low + dx * (self.x_high - self.x_low - 1)
                z = self.z_low + dz * (self.z_high - self.z_low - 1)
                for y in range(floor_y, floor_y+self.story_size):
                    setBlock(x, y, z, self.blockpalette.corner)

        # place torch in the middle
        middle_x = int(np.average([self.x_high, self.x_low]))
        middle_z = int(np.average([self.z_high, self.z_low]))
        setBlock(middle_x, floor_y+1, middle_z, "torch")

        if(self.size_x > 6 and self.size_z > 7):
            self.interior(floor_y)  

        # roof
        y = self.door_y -2 + self.n_stories*self.story_size
        # find direction
        if self.x_high - self.x_low < self.z_high - self.z_low:
            for i in range(0, self.x_high - self.x_low + 2, 2):
                halfI = int(i / 2)
                for z in range(self.z_low-1, self.z_high+1):
                    setBlock(self.x_low-1 + halfI, y+halfI, z, self.blockpalette.roof + "_stairs[half=bottom, facing=east]")
                    setBlock(self.x_high - halfI, y+halfI, z, self.blockpalette.roof+ "_stairs[half=bottom, facing=west]")

            if(self.odd_length):
                halfI = int((self.x_high - self.x_low + 2)/2)
                for z in range(self.z_low-1, self.z_high+1):
                    setBlock(self.x_low-1 + halfI, y+halfI, z, self.blockpalette.roof+ "_slab[type=bottom]")

            # windows off top floor. Dependend on the roof direction
            start_y = floor_y+2
            pillar_distance_z = int((self.z_high - 2 - self.z_low - 2 )/ (self.window_pillars_z + 1))
            for y in range(0, max(1, self.window_height-1)):
                for z in range(self.z_low + 2, self.z_high - 2):
                    setBlock(self.x_low, start_y-y, z, self.blockpalette.window)
                    setBlock(self.x_high - 1, start_y-y, z, self.blockpalette.window)
            
                for i in range(self.window_pillars_z):
                    setBlock(self.x_low, start_y-y, self.z_low + 2 + pillar_distance_z*(i+1), self.blockpalette.wall)
                    setBlock(self.x_high - 1, start_y-y, self.z_low + 2 + pillar_distance_z*(i+1), self.blockpalette.wall)

                # 3 open
                
            # 1 small windows
            # 2 larger window
            if(self.window_height == 1 or self.window_height == 2):
                #place windows
                for y in range(start_y, start_y+self.window_height):
                    for x in range(self.x_low+2, self.x_high -2):
                        setBlock(x, y, self.z_low, self.blockpalette.window)
                        setBlock(x, y, self.z_high - 1, self.blockpalette.window)

                    pillar_distance_x = int((self.x_high - 2 - self.x_low - 2 )/ (self.window_pillars_x + 1))
                    for i in range(self.window_pillars_x):
                        setBlock(self.x_low + 2 + pillar_distance_x*(i+1), y, self.z_low, self.blockpalette.wall)
                        setBlock(self.x_low + 2 + pillar_distance_x*(i+1), y, self.z_high - 1, self.blockpalette.wall)
                
                # place rest of wall
                y_temp = floor_y+4
                for i in range(0, self.x_high - self.x_low, 2):
                    halfI = int(i / 2)
                    for j in range(y_temp, y_temp+halfI):
                        setBlock(self.x_low + halfI, j, self.z_low, self.blockpalette.wall)
                        setBlock(self.x_low + halfI, j, self.z_high-1, self.blockpalette.wall)
                        setBlock(self.x_high - halfI-1, j, self.z_low, self.blockpalette.wall)
                        setBlock(self.x_high - halfI-1, j, self.z_high-1, self.blockpalette.wall)
            else:
                # almost all windows
                start_y = floor_y + 1
                for y in range(start_y, start_y+self.window_height):
                    for x in range(self.x_low+2, self.x_high -2):
                        setBlock(x, y, self.z_low, self.blockpalette.window)
                        setBlock(x, y, self.z_high - 1, self.blockpalette.window)
                
                # place the wall
                y_temp = floor_y+4
                for i in range(2, self.x_high - self.x_low, 2):
                    halfI = int(i / 2)
                    setBlock(self.x_low + halfI, y_temp+halfI-1, self.z_low, self.blockpalette.wall)
                    setBlock(self.x_low + halfI, y_temp+halfI-1, self.z_high-1, self.blockpalette.wall)
                    setBlock(self.x_high - halfI-1, y_temp+halfI-1, self.z_low, self.blockpalette.wall)
                    setBlock(self.x_high - halfI-1, y_temp+halfI-1, self.z_high-1, self.blockpalette.wall)

                # place the rest of the glass
                for i in range(4, self.x_high - self.x_low, 2):
                    halfI = int(i / 2)
                    for j in range(y_temp, y_temp+halfI):
                        setBlock(self.x_low + halfI, j-1, self.z_low, self.blockpalette.window)
                        setBlock(self.x_low + halfI, j-1, self.z_high-1, self.blockpalette.window)
                        setBlock(self.x_high - halfI-1, j-1, self.z_low, self.blockpalette.window)
                        setBlock(self.x_high - halfI-1, j-1, self.z_high-1, self.blockpalette.window)
                pass
                

        else:
            for i in range(0, self.z_high - self.z_low + 2, 2):
                halfI = int(i / 2)
                for x in range(self.x_low-1, self.x_high+1):
                    setBlock(x, y+halfI, self.z_low-1 + halfI, self.blockpalette.roof + "_stairs[half=bottom, facing=south]")
                    setBlock(x, y+halfI, self.z_high - halfI, self.blockpalette.roof+ "_stairs[half=bottom, facing=north]")

            if(self.odd_width):
                halfI = int((self.z_high - self.z_low + 2)/2)
                for x in range(self.x_low-1, self.x_high+1):
                    setBlock(x, y+halfI, self.z_low-1 + halfI, self.blockpalette.roof+ "_slab[type=bottom]")

            # windows off top floor. Dependend on the roof direction
            start_y = floor_y+2
            pillar_distance_x = int((self.x_high - 2 - self.x_low - 2 )/ (self.window_pillars_x + 1))
            for y in range(0, max(1, self.window_height-1)):
                for x in range(self.x_low + 2, self.x_high - 2):
                    setBlock(x, start_y-y, self.z_low, self.blockpalette.window)
                    setBlock(x, start_y-y, self.z_high - 1, self.blockpalette.window)
                
                for i in range(self.window_pillars_x):
                    setBlock(self.x_low + 2 + pillar_distance_x*(i+1), start_y-y, self.z_low, self.blockpalette.wall)
                    setBlock(self.x_low + 2 + pillar_distance_x*(i+1), start_y-y, self.z_high - 1, self.blockpalette.wall)
            
            if(self.window_height == 1 or self.window_height == 2):
                for y in range(start_y, start_y+self.window_height):
                    #place windows
                    for z in range(self.z_low+2, self.z_high -2):
                        setBlock(self.x_low, y, z, self.blockpalette.window)
                        setBlock(self.x_high - 1, y, z, self.blockpalette.window)

                    pillar_distance_x = int((self.x_high - 2 - self.x_low - 2 )/ (self.window_pillars_x + 1))
                    for i in range(self.window_pillars_x):
                        setBlock(self.x_low, y, self.z_low + 2 + pillar_distance_x*(i+1), self.blockpalette.wall)
                        setBlock(self.x_high - 1, y, self.z_low + 2 + pillar_distance_x*(i+1), self.blockpalette.wall)
                
                # place rest of wall
                y_temp = floor_y+4
                for i in range(0, self.z_high - self.z_low, 2):
                    halfI = int(i / 2)
                    for j in range(y_temp, y_temp+halfI):
                        setBlock(self.x_low, j, self.z_low+ halfI, self.blockpalette.wall)
                        setBlock(self.x_high-1, j, self.z_low+ halfI, self.blockpalette.wall)
                        setBlock(self.x_low , j, self.z_high- halfI-1, self.blockpalette.wall)
                        setBlock(self.x_high-1 , j, self.z_high- halfI-1, self.blockpalette.wall)
            else:
                # almost all windows
                start_y = floor_y + 1
                for y in range(start_y, start_y+self.window_height):
                    for z in range(self.z_low+2, self.z_high -2):
                        setBlock(self.x_low, y, z, self.blockpalette.window)
                        setBlock(self.x_high- 1, y, z, self.blockpalette.window)
                
                # place the wall
                y_temp = floor_y+4
                for i in range(2, self.z_high - self.z_low, 2):
                    halfI = int(i / 2)
                    setBlock(self.x_low, y_temp+halfI-1, self.z_low+ halfI, self.blockpalette.wall)
                    setBlock(self.x_high-1, y_temp+halfI-1, self.z_low+ halfI, self.blockpalette.wall)
                    setBlock(self.x_low , y_temp+halfI-1, self.z_high- halfI-1, self.blockpalette.wall)
                    setBlock(self.x_high-1 , y_temp+halfI-1, self.z_high- halfI-1, self.blockpalette.wall)

                # place the rest of the glass
                for i in range(4, self.z_high - self.z_low, 2):
                    halfI = int(i / 2)
                    for j in range(y_temp, y_temp+halfI):
                        setBlock(self.x_low, j-1, self.z_low+ halfI, self.blockpalette.window)
                        setBlock(self.x_high-1, j-1, self.z_low+ halfI, self.blockpalette.window)
                        setBlock(self.x_low , j-1, self.z_high- halfI-1, self.blockpalette.window)
                        setBlock(self.x_high-1 , j-1, self.z_high- halfI-1, self.blockpalette.window)
        pass

    def interior(self, floor_y):
        chances = np.random.rand(3)
        middle_x = int(np.average([self.x_high, self.x_low]))
        middle_z = int(np.average([self.z_high, self.z_low]))
        if(chances[0] < 0.3):
            # place bed 
            setBlock(self.x_high-2, floor_y+1, middle_z, "red_bed[facing=north, part=foot]")
            setBlock(self.x_high-2, floor_y+1, middle_z-1, "red_bed[facing=north, part=head]")

        if(chances[1] < 0.8):
            # place crafting table and furnace in corner
            setBlock(self.x_low+1, floor_y+1, self.z_high-2, "furnace")
            setBlock(self.x_low+1, floor_y+2, self.z_high-2, "crafting_table")

        if(chances[2] < 0.5):
            # place bench looking out the window
            setBlock(middle_x, floor_y+1, self.z_low+2, "quartz_stairs[facing=south, half=bottom]")
            setBlock(middle_x-1, floor_y+1, self.z_low+2, "quartz_stairs[facing=south, half=bottom]")
            setBlock(middle_x-2, floor_y+1, self.z_low+2, "birch_wall_sign[facing=west]")
            setBlock(middle_x+1, floor_y+1, self.z_low+2, "birch_wall_sign[facing=east]")
        pass
def heightAt(x, z):
    """Access height using local coordinates."""
    # Warning:
    # Heightmap coordinates are not equal to world coordinates!
    return heightmap[(x - area[0], z - area[1])]

# more accurate version of heightAt
# uses world coordinates
# gives the y of the lowest air block
def find_lowest(x,z):
    potential_y = heightAt(x, z)
    if(interfaceUtils.getBlock(x, potential_y, z) == "minecraft:air"):
        # air means that we need to go lower
        while(interfaceUtils.getBlock(x, potential_y, z) == "minecraft:air"):
            potential_y -= 1
        potential_y += 1
    else:
        # need to go higher
        while(interfaceUtils.getBlock(x, potential_y, z) != "minecraft:air"):
            potential_y += 1
    return potential_y

def setBlock(x, y, z, block):
    """Place blocks or add them to batch."""
    if USE_BATCHING:
        # add block to buffer, send once buffer has 100 items in it
        interfaceUtils.placeBlockBatched(x, y, z, block, 100)
    else:
        interfaceUtils.setBlock(x, y, z, block)


if __name__ == '__main__':
    print(f"Build area is at position {area[0]}, {area[1]} with size {area[2]}, {area[3]}")
    # load the world data
    # this uses the /chunks endpoint in the background
    worldSlice = WorldSlice(area)
    # calculate a heightmap suitable for building:
    heightmap = mapUtils.calcGoodHeightmap(worldSlice)

    print("Starting location search")
    house = House()
    house.get_door_location(5000)
    print("Location found:", house.door_x, house.door_y, house.door_z)
    house.build_house(teleport=True)
    print("House build.")
    if USE_BATCHING:
        # we need to send any blocks remaining in the buffer
        interfaceUtils.sendBlocks()