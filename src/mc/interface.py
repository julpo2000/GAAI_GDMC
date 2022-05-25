"""
Wrappers around gdpc v5.0 that work with vectors
"""

from typing import Union, Optional, List
from glm import ivec3

from util.util import stdoutToStderr

with stdoutToStderr(): # GDPC outputting to stdout on import messes with some scripts
    from gdpc import interface, worldLoader

from .vectorUtil import Transform, Rect, areaBetween
from .block import Block

import requests
from requests.exceptions import ConnectionError
session = requests.Session()


def getBuildArea():
    with stdoutToStderr():
        beginX, beginY, beginZ, endX, endY, endZ = interface.requestBuildArea()
    return areaBetween(ivec3(beginX, beginY, beginZ), ivec3(endX, endY, endZ))


def getWorldSlice(rect: Rect):
    assert isinstance(rect, Rect) # To protect from calling this with an Area
    return worldLoader.WorldSlice(rect.begin[0], rect.begin[1], rect.end[0], rect.end[1])


def run_command(command):
    """**Executes one or multiple minecraft commands (separated by newlines).**"""
    print("running cmd " + command)
    url = 'http://localhost:9000/command'
    try:
        response = session.post(url, bytes(command, "utf-8"))
    except ConnectionError:
        return "connection error"
    return response.text


class Interface:
    """ Wrapper around gdpc v5.0's Interface class """
    def __init__(
        self,
        transform   = Transform(),
        buffering   = False,
        bufferLimit = 1024,
        caching     = False,
        cacheLimit  = 8192,
    ):
        self.transform = transform
        self.gdpcInterface = interface.Interface(
            buffering=buffering, bufferlimit=bufferLimit, caching=caching, cachelimit=cacheLimit
        )


    @property
    def buffering(self) -> bool:
        return self.gdpcInterface.isBuffering()

    @buffering.setter
    def buffering(self, value: bool):
        self.gdpcInterface.setBuffering(value, notify=False)

    @property
    def bufferLimit(self) -> int:
        return self.gdpcInterface.getBufferLimit()

    @bufferLimit.setter
    def bufferLimit(self, value: int):
        self.gdpcInterface.setBufferLimit(value)

    @property
    def caching(self):
        return self.gdpcInterface.isCaching()

    @caching.setter
    def caching(self, value: int):
        self.gdpcInterface.setCaching(value)

    @property
    def cacheLimit(self):
        return self.gdpcInterface.getCacheLimit()

    @cacheLimit.setter
    def cacheLimit(self, value: int):
        self.gdpcInterface.setCacheLimit()


    def localToGlobal(self, t: Transform):
        return self.transform.compose(t)

    def globalToLocal(self, t: Transform):
        return self.transform.invCompose(t)


    def placeStringGlobal(
        self,
        position:     ivec3,
        block_string: str,
        replace:      Optional[Union[str, List[str]]] = None,
    ):
        with stdoutToStderr():
            self.gdpcInterface.placeBlock(position.x, position.y, position.z, block_string, replace)


    def placeBlockGlobal(
        self,
        position: ivec3,
        rotation: int,
        block:    Block,
        replace:  Optional[Union[str, List[str]]] = None,
    ):
        with stdoutToStderr():
            self.placeStringGlobal(position, block.toString(rotation), replace)


    def placeBlock(
        self,
        t:       Union[Transform, ivec3],
        block:   Block,
        replace: Optional[Union[str, List[str]]] = None,
    ):
        if isinstance(t, ivec3): t = Transform(t)
        gt = self.localToGlobal(t)
        self.placeBlockGlobal(gt.translation, gt.rotation, block, replace)


    def sendBufferedBlocks(self, retries = 5):
        with stdoutToStderr():
            self.gdpcInterface.sendBlocks(retries=retries)


    # TODO: if need be, we can wrap gdpcInterface.getBlock() as well.
