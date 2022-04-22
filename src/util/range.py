from enum import auto
from typing import TypeVar, Generic
from dataclasses import dataclass

T = TypeVar('T')

'''
Range of [min,max).
'''
@dataclass
class Range(Generic[T]):
    min: T = auto()
    max: T = auto()
