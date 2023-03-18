from dataclasses import dataclass
from typing import List, Union
from gdpc.model import Model
from gdpc.transform import Transform


@dataclass
class Wall:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, editor):
        self.model.build(editor, self.transform, substitutions=self.substitutions)


@dataclass
class Floor:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, editor):
        self.model.build(editor, self.transform, substitutions=self.substitutions)


@dataclass
class RoofQuarter:
    model: Model
    transform: Transform
    substitutions: dict = None

    def build(self, editor):
        self.model.build(editor, self.transform, substitutions=self.substitutions)


@dataclass
class Roof:
    roof_quarters: List[RoofQuarter]

    def build(self, editor):
        for quarter in self.roof_quarters:
            quarter.build(editor)


@dataclass
class Cell:
    walls: List[Wall]
    floor: Floor

    def build(self, editor):
        if self.floor is not None:
            self.floor.build(editor)

        for wall in self.walls:
            wall.build(editor)


@dataclass
class Stack:
    cells: List[Cell]
    roof: Roof
    late_place: bool

    def build_cells(self, editor):
        for cell in self.cells:
            cell.build(editor)

    def build_roof(self, editor):
        self.roof.build(editor)


