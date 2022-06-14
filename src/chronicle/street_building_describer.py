# from chronicle.chronicle import Chronicle
from chronicle.describer import Describer
import random
import numpy as np
from agents.plot import Plot
from language.dictionary import Dictionary
from language.grammar import Case, Grammar
from names.generate_names import Person, generate_cityname, generate_firstname
from typing import List

class StreetBuildingDescriber(Describer):
    # book: Chronicle

    def __init__(self, book, plot):
        self.plot: Plot = plot
        self.occupant: Person = Person.get_random()
        self.occupant.surname = self.plot.family_name
        super().__init__(book)


    def describe(self) -> None:
        type = self.book.get_plot_name(self.plot)
        # skip half of residential for story-sake
        if type == "residential" and bool(random.getrandbits(1)):
            return
        self.describe_move()
        if type == "industrial":
            self.describe_industry()
        elif type == "commercial":
            self.describe_commerce()
        self.describe_address()


    def describe_industry(self):
        prn = Grammar.pronoun(self.occupant.is_male)
        obj_prn = Grammar.pronoun(self.occupant.is_male, Case.OBJ)
        self.write(f"{prn} started a industrial facility in town and {prn} processes goods that are delivered here from the nearby city of {self.book.nearby_city()}.")
        count = random.randint(1,4)
        self.write(f"{prn} has {Grammar.noun_counter('employee', count)} working for {obj_prn}.")
        

    def describe_commerce(self):
        self.write(f"{Grammar.pronoun(self.occupant.is_male)} opened a store in the city.")
        p_prn = Grammar.pronoun(self.occupant.is_male, Case.GEN)
        if np.random.uniform() < 0.5:
            self.write(f"Unfortunately, {p_prn} business is not doing so well due to {self.bad_business()}.")
        else:
            self.write(f"Moreover, {p_prn} business is doing great due to {self.good_business()}.")


    def describe_address(self):
        road_name = self.get_road_name()
        self.write(f"{Grammar.pronoun(self.occupant.is_male, Case.GEN)} current address is {road_name} {self.plot.house_number}.")


    def bad_business(self):
        options = ["lacking supplies", "a rat infestation", f"people visiting the nearby city of {self.book.nearby_city()} for shopping instead"]
        return np.random.choice(options)


    def good_business(self):
        options = ["high quality products", f"{Dictionary.positive_adjective()} customer service", "being the cheapest in town"]
        return np.random.choice(options)


    def describe_move(self):
        self.write(f"In the year {self.plot.year_built}, {self.occupant.fullname} {Dictionary.syn_move_house()}.")
        prn = Grammar.pronoun(self.occupant.is_male)
        self.write(f"{prn} is originally from {self.book.nearby_city()}.")
        if np.random.uniform() < 0.33:
            self.write(f"{prn} has no relatives in the city.")
        else:
            spouse = "wife" if self.occupant.is_male else "husband"
            self.write(f"{prn} has a {spouse}.")
            spouse_prn = Grammar.pronoun(not self.occupant.is_male, Case.GEN)
            spouse_name = generate_firstname(is_male=not self.occupant.is_male)
            self.write(f"{spouse_prn} name is {spouse_name} {self.occupant.surname}.")
            n_child = random.randint(0,2)
            self.write(f"They have {Grammar.noun_counter('child', n_child, 'children')}.")


    def get_road_name(self):
        return self.book.world.roads[self.plot.road_id - 1].name