"""
Wrappers around gdpc v5.0 that work with vectors
"""

import time
from typing import Union, Optional, List
from copy import copy
from concurrent import futures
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
            buffering   = buffering,
            bufferlimit = bufferLimit + 1, # +1 so we can intercept the buffer flushes
            caching     = caching,
            cachelimit  = cacheLimit
        )
        self.__buffer_flush_executor = futures.ThreadPoolExecutor(max_workers=8)
        self.__buffer_flush_futures: List[futures.Future] = []


    @property
    def buffering(self) -> bool:
        return self.gdpcInterface.isBuffering()

    @buffering.setter
    def buffering(self, value: bool):
        self.gdpcInterface.setBuffering(value, notify=False)

    @property
    def bufferLimit(self) -> int:
        return self.gdpcInterface.getBufferLimit() - 1

    @bufferLimit.setter
    def bufferLimit(self, value: int):
        self.gdpcInterface.setBufferLimit(value + 1)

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
        # Redirect all buffer flushes to self.sendBufferedBlocks, so we can implement automatic
        # multithreaded buffer flushing.
        if len(self.gdpcInterface.buffer) == self.bufferLimit:
            self.sendBufferedBlocks()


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
        """ Buffer flushes are multithreaded. To await them, use awaitBufferFlushes(). """

        # Clean up finished buffer flush futures
        self.__buffer_flush_futures = [
            future for future in self.__buffer_flush_futures if not future.done()
        ]

        gdpc_interface_copy = copy(self.gdpcInterface) # A shallow copy is good enough here
        def task():
            with stdoutToStderr():
                gdpc_interface_copy.sendBlocks(retries=retries)

        # Submit the task
        future = self.__buffer_flush_executor.submit(task)
        self.__buffer_flush_futures.append(future)

        # Empty the buffer (the thread has a copy of the reference)
        self.gdpcInterface.buffer = []


    def awaitBufferFlushes(self, timeout: Optional[float] = None):
        """ Await all pending buffer flushes """
        futures.wait(self.__buffer_flush_futures, timeout)
        self.__buffer_flush_futures = []


    # TODO: if need be, we can wrap gdpcInterface.getBlock() as well.
