from gdpc import interface, worldLoader

from vectors import vec3, Area

def getBuildArea():
    beginX, beginY, beginZ, endX, endY, endZ = interface.requestBuildArea()
    offset = vec3(beginX, beginY, beginZ)
    size = vec3(endX, endY, endZ) - offset + 1
    return Area(offset, size)


def getWorldSlice(area: Area):
    return worldLoader.WorldSlice(area.begin()[0], area.begin()[2], area.end()[0], area.end()[2])
