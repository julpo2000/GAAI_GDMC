import interfaceUtils
import numpy as np


class WorldPosition:
    def __init__(self, x, y, z, blocktype=None):
        self.x = x
        self.y = y
        self.z = z
        self.blocktype = blocktype
        # self.blocktype = interfaceUtils.getBlock(self.x, self.y, self.z)

    def normalize(self):
        if self.x == 0:
            self.x = 0
        else:
            self.x = 1 if self.x > 0 else -1

        if self.y == 0:
            self.y = 0
        else:
            self.y = 1 if self.y > 0 else -1

        if self.z == 0:
            self.z = 0
        else:
            self.z = 1 if self.z > 0 else -1

        return self

    def __add__(self, other):
        new_x = self.x + other.x
        new_y = self.y + other.y
        new_z = self.z + other.z
        return WorldPosition(new_x, new_y, new_z)

    def __sub__(self, other):
        new_x = self.x - other.x
        new_y = self.y - other.y
        new_z = self.z - other.z
        return WorldPosition(new_x, new_y, new_z)

    def __mul__(self, other):
        new_x = int(self.x * other)
        new_y = int(self.y * other)
        new_z = int(self.z * other)
        return WorldPosition(new_x, new_y, new_z)

    def __str__(self):
        return "WorldPosition = x: " + str(self.x) + " y: " + str(self.y) + " z: " + str(self.z) + " blocktype: " + str(self.blocktype)


class WorldVolume:
    def __init__(self):
        self.contains = []

        self.index_order_array = None
        self.x_length = None
        self.y_length = None
        self.z_length = None

    def generate_box(self, point1, point2):
        start_x = point1.x if point1.x < point2.x else point2.x
        start_y = point1.y if point1.y < point2.y else point2.y
        start_z = point1.z if point1.z < point2.z else point2.z

        self.x_length = abs(point1.x - point2.x) + 1
        self.y_length = abs(point1.y - point2.y) + 1
        self.z_length = abs(point1.z - point2.z) + 1


        self.index_order_array = np.zeros((self.x_length, self.y_length, self.z_length))

        k = 0
        for x in range(self.x_length):
            for y in range(self.y_length):
                for z in range(self.z_length):
                    self.contains.append(WorldPosition(start_x + x, start_y + y, start_z + z))
                    self.index_order_array[x, y, z] = int(k)
                    k += 1

    def set_block_type(self, x, y, z, blocktype):
        self.contains[int(self.index_order_array[x, y, z])].blocktype = blocktype

    def get_block_type(self, x, y, z):
        return self.contains[int(self.index_order_array[x, y, z])].blocktype

    def print_all_blocks(self):
        for block in self.contains:
            print(block)

    # rotation around y by n*90 degrees
    def rotate(self, n):
        rotated_array = np.rot90(self.index_order_array, k=n, axes=(0, 2))
        self.index_order_array = rotated_array

    def __add__(self, other):
        new_volume = WorldVolume()
        if type(other) is WorldVolume:
            new_volume.contains = self.contains + other.contains
        if type(other) is WorldPosition:
            new_volume.contains = self.contains
            new_volume.contains.append(other)
        return new_volume

    def __str__(self):
        return "WorldVolume containing " + str(len(self.contains)) + " blocks"

    def __iter__(self):
        return iter(self.contains)

