import random
from WorldPosition import WorldPosition, WorldVolume
from GameAIAssigment1.Room import Room
import math


## /fill ~-15 ~0 ~-15 ~16 ~31 ~16 air


class House:
    def __init__(self, foundation_volume, build_area):
        self.foundation_volume = foundation_volume
        self.build_area = build_area

        self.min_x = math.inf
        self.min_z = math.inf
        self.max_x = -math.inf
        self.max_z = -math.inf
        self.foundation_y = 0

        self.corners = []
        self.floor = WorldVolume()
        self.walls = [WorldVolume(), WorldVolume(), WorldVolume(), WorldVolume()]
        self.roof = WorldVolume()
        self.inside_beams = WorldVolume()
        self.inside_lights = WorldVolume()
        self.furniture_corners = [WorldVolume(), WorldVolume(), WorldVolume(), WorldVolume()]
        self.space_to_clear = WorldVolume()

        self.wood_types = random.sample(["oak_", "spruce_", "birch_", "jungle_", "acacia_", "dark_oak_"], 2 + random.randrange(2))
        print(self.wood_types)

        self.pillar_type = random.choice(["",  "stripped_"])
        self.corner_wood_type = random.choice(self.wood_types)

        self.generate_layout()
        self.build_floor()
        self.build_walls()
        self.build_roof()
        self.build_furniture()

    def generate_layout(self):
        for block in self.foundation_volume:
            if block.x < self.min_x:
                self.min_x = block.x
            if block.z < self.min_z:
                self.min_z = block.z

            if block.x > self.max_x:
                self.max_x = block.x
            if block.z > self.max_z:
                self.max_z = block.z

            self.foundation_y = block.y

        self.corners = [WorldPosition(self.min_x, self.foundation_y + 1, self.min_z),
                        WorldPosition(self.max_x, self.foundation_y + 1, self.min_z),
                        WorldPosition(self.max_x, self.foundation_y + 1, self.max_z),
                        WorldPosition(self.min_x, self.foundation_y + 1, self.max_z),
                        ]

        for i, wall in enumerate(self.walls):
            wall.generate_box(self.corners[(i + 1) % 4], self.corners[i] + WorldPosition(0, 2, 0))

        self.roof.generate_box(self.corners[0] + WorldPosition(-1, 3, -1), self.corners[2] + WorldPosition(1, 9, 1))
        self.floor.generate_box(self.corners[0] + WorldPosition(0, -1, 0), self.corners[2] + WorldPosition(0, -1, 0))
        self.space_to_clear.generate_box(self.corners[0], self.corners[2] + WorldPosition(0, 6, 0))

        for x in range(self.space_to_clear.x_length):
            for y in range(self.space_to_clear.y_length):
                for z in range(self.space_to_clear.z_length):
                    self.space_to_clear.set_block_type(x, y, z, "air")

        corner_offsets = [WorldPosition(1, 2, 1), WorldPosition(-1, 2, 1), WorldPosition(-1, 2, -1),
                           WorldPosition(1, 2, -1)]

        for i, furniture_corner in enumerate(self.furniture_corners):
            furniture_corner.generate_box(self.corners[i] + corner_offsets[i], self.corners[i] - (self.corners[i] - self.corners[(i + 2) % 4]).normalize()*3)

    def build_floor(self):
        floor_wood_type = random.choice(self.wood_types)

        for block in self.floor:
            block.blocktype = floor_wood_type + "planks"

        # extending corner pillars down to floor
        self.floor.set_block_type(0, 0, 0, self.pillar_type + self.corner_wood_type + "log")
        self.floor.set_block_type(-1, 0, 0, self.pillar_type + self.corner_wood_type + "log")
        self.floor.set_block_type(-1, 0, -1, self.pillar_type + self.corner_wood_type + "log")
        self.floor.set_block_type(0, 0, -1, self.pillar_type + self.corner_wood_type + "log")


    def build_walls(self):
        wall_facing = {0: "south", 1: "west", 2: "north", 3: "east"}
        door_wall = random.randrange(4)
        pillar_spacing = random.choice(["center", "interval"])

        spacing = random.choice([2, 3])

        extra_support_wood_type = random.choice(self.wood_types)
        door_wood_type = random.choice(self.wood_types)
        wall_wood_type = random.choice(self.wood_types)

        for i, wall in enumerate(self.walls):
            x_length = wall.x_length
            y_length = wall.y_length
            z_length = wall.z_length

            glass = bool(random.getrandbits(1))

            for x in range(x_length):
                for y in range(y_length):
                    for z in range(z_length):
                        wall.set_block_type(x, y, z, wall_wood_type + "planks")
                        if y == 1 and glass:
                            wall.set_block_type(x, y, z, "glass_pane")

            # corners should be pillars
            for y in range(y_length):
                wall.set_block_type(0, y, 0, self.pillar_type + self.corner_wood_type + "log")
                wall.set_block_type(-1, y, -1, self.pillar_type + self.corner_wood_type + "log")

            if i == door_wall:
                # place door in center of wall
                if x_length > z_length:
                    wall.set_block_type(int(x_length/2), 0, 0, door_wood_type + "door[facing=" + wall_facing[i] + ", half=lower]")
                    wall.set_block_type(int(x_length / 2), 1, 0, door_wood_type + "door[facing=" + wall_facing[i] + ", half=upper]")
                    wall.set_block_type(int(x_length / 2), 2, 0, self.pillar_type + door_wood_type + "log[axis=x]")
                    for y in range(y_length):
                        wall.set_block_type(int(x_length / 2) - 1, y, 0, self.pillar_type + door_wood_type + "log")
                        wall.set_block_type(int(x_length / 2) + 1, y, 0, self.pillar_type + door_wood_type + "log")
                else:
                    wall.set_block_type(0, 0, int(z_length / 2), door_wood_type + "door[facing=" + wall_facing[i] + ", half=lower]")
                    wall.set_block_type(0, 1, int(z_length / 2), door_wood_type + "door[facing=" + wall_facing[i] + ", half=upper]")
                    wall.set_block_type(0, 2, int(z_length / 2), self.pillar_type + door_wood_type + "log[axis=z]")
                    for y in range(y_length):
                        wall.set_block_type(0, y, int(z_length / 2) - 1, self.pillar_type + door_wood_type + "log")
                        wall.set_block_type(0, y, int(z_length / 2) + 1, self.pillar_type + door_wood_type + "log")
            else:
                if pillar_spacing == "center":
                    for y in range(y_length):
                        if x_length > z_length:
                            wall.set_block_type(int(x_length / 2), y, 0, self.pillar_type + extra_support_wood_type + "log")
                        else:
                            wall.set_block_type(0, y, int(z_length / 2), self.pillar_type + extra_support_wood_type + "log")
                elif pillar_spacing == "interval":
                    for y in range(y_length):
                        if x_length > z_length:
                            wall.set_block_type(int(x_length) - 1 - spacing, y, 0, self.pillar_type + extra_support_wood_type + "log")
                            wall.set_block_type(spacing, y, 0, self.pillar_type + extra_support_wood_type + "log")
                        else:
                            wall.set_block_type(0, y, int(z_length) - 1 - spacing, self.pillar_type + extra_support_wood_type + "log")
                            wall.set_block_type(0, y, spacing, self.pillar_type + extra_support_wood_type + "log")


        # inside beams
        self.inside_beams.generate_box(self.corners[0] + WorldPosition(0, 3, 0), self.corners[2] + WorldPosition(0, 3, 0))
        self.inside_lights.generate_box(self.corners[0] + WorldPosition(0, 2, 0), self.corners[2] + WorldPosition(0, 2, 0))
        beams_wood = random.choice(self.wood_types)

        wall = self.walls[(door_wall + 1) % 4]
        if pillar_spacing == "center":
            if wall.x_length > wall.z_length:
                for z in range(self.walls[door_wall].z_length):
                    self.inside_beams.set_block_type(int(wall.x_length / 2), 0, z, self.pillar_type + beams_wood + "log[axis=z]")
                self.inside_lights.set_block_type(int(wall.x_length / 2), 0, 1, "lantern[hanging=true]")
                self.inside_lights.set_block_type(int(wall.x_length / 2), 0, -2, "lantern[hanging=true]")
            else:
                for x in range(self.walls[door_wall].x_length):
                    self.inside_beams.set_block_type(x, 0, int(wall.z_length / 2), self.pillar_type + beams_wood + "log[axis=x]")
                self.inside_lights.set_block_type(1, 0, int(wall.z_length / 2), "lantern[hanging=true]")
                self.inside_lights.set_block_type(-2, 0, int(wall.z_length / 2), "lantern[hanging=true]")

        elif pillar_spacing == "interval":
            if wall.x_length > wall.z_length:
                for z in range(self.walls[door_wall].z_length):
                    self.inside_beams.set_block_type(int(wall.x_length) - 1 - spacing, 0, z, self.pillar_type + beams_wood + "log[axis=z]")
                    self.inside_beams.set_block_type(spacing, 0, z, self.pillar_type + beams_wood + "log[axis=z]")
                self.inside_lights.set_block_type(int(wall.x_length) - 1 - spacing, 0, 1, "lantern[hanging=true]")
                self.inside_lights.set_block_type(int(wall.x_length) - 1 - spacing, 0, -2, "lantern[hanging=true]")
                self.inside_lights.set_block_type(spacing, 0, 1, "lantern[hanging=true]")
                self.inside_lights.set_block_type(spacing, 0, -2, "lantern[hanging=true]")
            else:
                for x in range(self.walls[door_wall].x_length):
                    self.inside_beams.set_block_type(x, 0, int(wall.z_length) - 1 - spacing, self.pillar_type + beams_wood + "log[axis=x]")
                    self.inside_beams.set_block_type(x, 0, spacing, self.pillar_type + beams_wood + "log[axis=x]")
                self.inside_lights.set_block_type(1, 0, int(wall.z_length) - 1 - spacing, "lantern[hanging=true]")
                self.inside_lights.set_block_type(-2, 0, int(wall.z_length) - 1 - spacing, "lantern[hanging=true]")
                self.inside_lights.set_block_type(1, 0, spacing, "lantern[hanging=true]")
                self.inside_lights.set_block_type(-2, 0, spacing, "lantern[hanging=true]")

    def build_roof(self):
        wall_facing = {0: "south", 1: "west", 2: "north", 3: "east"}

        for block in self.roof:
            block.blocktype = "air"

        roof_wood = random.choice(self.wood_types)

        # edge layer of roof
        for x in range(self.roof.x_length):
            self.roof.set_block_type(x, 0, 0, roof_wood + "stairs[facing=" + wall_facing[0] + ", half=bottom]")
            self.roof.set_block_type(x, 0, -1, roof_wood + "stairs[facing=" + wall_facing[2] + ", half=bottom]")
        for z in range(self.roof.z_length):
            self.roof.set_block_type(0, 0, z, roof_wood + "stairs[facing=" + wall_facing[3] + ", half=bottom]")
            self.roof.set_block_type(-1, 0, z, roof_wood + "stairs[facing=" + wall_facing[1] + ", half=bottom]")

        # full roof
        slab_type = ["slab[type=bottom]", "planks"]
        for y in range(1, self.roof.y_length):
            for i in range(2):
                if (y - 1) * 2 + i + 1 < int(self.roof.x_length/2) + 1:
                    for z in range((y - 1) * 2 + i + 1, self.roof.z_length - ((y - 1) * 2 + i) - 1):
                        self.roof.set_block_type((y - 1) * 2 + i + 1, y, z, roof_wood + slab_type[i])
                        self.roof.set_block_type(-2 - ((y - 1) * 2 + i), y, z, roof_wood + slab_type[i])

                if (y - 1) * 2 + i + 1 < int(self.roof.z_length/2) + 1:
                    for x in range((y - 1) * 2 + i + 1, self.roof.x_length - ((y - 1) * 2 + i) - 1):
                        self.roof.set_block_type(x, y, ((y - 1) * 2 + i) + 1, roof_wood + slab_type[i])
                        self.roof.set_block_type(x, y, -2 - ((y - 1) * 2 + i), roof_wood + slab_type[i])







        # detailing on 1 layer below roof
        support_offsets = [WorldPosition(1, 2, 0), WorldPosition(0, 2, 1), WorldPosition(-1, 2, 0), WorldPosition(0, 2, -1)]
        lantern_offsets = [WorldPosition(1, 2, 1), WorldPosition(-1, 2, 1), WorldPosition(-1, 2, -1), WorldPosition(1, 2, -1)]
        support_roof_wood = random.choice(self.wood_types)

        detail_volume = WorldVolume()
        for i, corner in enumerate(self.corners):
            pos1 = corner + lantern_offsets[(i + 2) % 4]
            pos1.blocktype = "lantern[hanging=true]"
            detail_volume += pos1

            for k in range(2):
                pos1 = corner + support_offsets[(i - k - 1) % 4]
                pos1.blocktype = support_roof_wood + "stairs[facing=" + wall_facing[(i - k) % 4] + ", half=top]"
                detail_volume += pos1

        self.roof += detail_volume

        inside_roof_support_wood = random.choice(self.wood_types)
        # support beams around top of walls
        beams = WorldVolume()
        beams.generate_box(self.corners[0] + WorldPosition(0, 3, 0), self.corners[2] + WorldPosition(0, 3, 0))

        for x in range(1, beams.x_length - 1):
            beams.set_block_type(x, 0, 0, self.pillar_type + inside_roof_support_wood + "log[axis=x]")
            beams.set_block_type(x, 0, -1, self.pillar_type + inside_roof_support_wood + "log[axis=x]")
        for z in range(1, beams.z_length - 1):
            beams.set_block_type(0, 0, z, self.pillar_type + inside_roof_support_wood + "log[axis=z]")
            beams.set_block_type(-1, 0, z, self.pillar_type + inside_roof_support_wood + "log[axis=z]")

        self.roof += beams

    def build_furniture(self):
        Room(self.furniture_corners, self.wood_types)






















