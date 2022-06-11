from typing import List
# from chronicle.chronicle import Chronicle
from chronicle.describer import Describer
from language.grammar import Grammar


class BlueprintDescriber(Describer):
    # book: Chronicle

    def describe(self) -> None:
        self.describe_streets()
        self.describe_street_buildings()


    def describe_streets(self):
        streets = self.get_streets()
        n_streets = len(streets)
        self.write(f"There {Grammar.to_be(n_streets)} {Grammar.noun_counter('street', n_streets)} in this city: { ', '.join(streets) }.")
        

    def get_streets(self) -> List[str]:
        streets = []
        for street in self.book.world.roads:
            streets.append(street.name)
        return streets


    def describe_street_buildings(self):
        n_res, n_com, n_ind = self.street_building_count()
        self.write(f"There {Grammar.to_be(n_res)} {Grammar.noun_counter('residential building', n_res)}, {Grammar.noun_counter('commercial building', n_com)}, and {Grammar.noun_counter('industrial building', n_ind)}.")


    def street_building_count(self):
        n_res = self.book.build_counts["residential"]
        n_com = self.book.build_counts["commercial"]
        n_ind = self.book.build_counts["industrial"]
        return n_res, n_com, n_ind
