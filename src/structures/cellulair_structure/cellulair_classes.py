from dataclasses import dataclass
from typing import List, Union
from mc.model import Model
from mc.vectorUtil import Transform


@dataclass
class Wall:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, itf):
        self.model.build(itf, t=self.transform, substitutions=self.substitutions)


@dataclass
class Floor:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, itf):
        self.model.build(itf, t=self.transform, substitutions=self.substitutions)


@dataclass
class RoofQuarter:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, itf):
        self.model.build(itf, t=self.transform, substitutions=self.substitutions)


@dataclass
class Roof:
    roof_quarters: List[RoofQuarter]

    def build(self, itf):
        for quarter in self.roof_quarters:
            quarter.build(itf)


@dataclass
class Cell:
    walls: List[Wall]
    floor: Floor

    def build(self, itf):
        if self.floor is not None:
            self.floor.build(itf)

        for wall in self.walls:
            wall.build(itf)


@dataclass
class Stack:
    cells: List[Cell]
    roof: Roof
    late_place: bool

    def build_cells(self, itf):
        for cell in self.cells:
            cell.build(itf)

    def build_roof(self, itf):
        self.roof.build(itf)


