import random
import numpy as np
from agents.plot import BuildingType, Plot
from agents.world import World
from chronicle.blueprint_describer import BlueprintDescriber
from chronicle.street_building_describer import StreetBuildingDescriber
from language.book import Book
from language.dictionary import Dictionary
from language.grammar import Case, Grammar
from names.generate_names import Person, generate_cityname
from typing import List
from mc.legacy_functions import vecString



class Chronicle(Book):
    def __init__(self, world: World):
        self.world = world
        self.mayor: Person = Person.get_random()
        self.plots = world.plots + world.misc_plots
        self.plots.sort(key=lambda x: x.year_built)
        self.nearby_cities: List[str] = self.generate_nearby_cities()
        self.build_counts = self.building_count()
        self.title = f"Chronicle of {world.world_data.city_name}"
        self.description = self.title
        self.author = self.mayor.fullname
        super().__init__()


    def generate_nearby_cities(self):
        cities = [generate_cityname() for _ in range(random.randint(3,5))]
        return cities


    def nearby_city(self):
        return np.random.choice(self.nearby_cities)


    def building_count(self) -> dict:
        build_counts: dict = {}
        build_counts["residential"] = 0
        build_counts["commercial"] = 0
        build_counts["industrial"] = 0
        for plot in self.plots:
            key = self.get_plot_name(plot)
            self.add_to_count(key, build_counts)
        return build_counts


    def get_plot_name(self, plot: Plot) -> str:
        if plot.name == "street_building":
            if plot.building_type == BuildingType.Residential:
                return "residential"
            elif plot.building_type == BuildingType.Commerce:
                return "commercial"
            elif plot.building_type == BuildingType.Industry:
                return "industrial"
        else:
            return plot.name


    def add_to_count(self, key, dict) -> None:
        if key in dict:
            dict[key] += 1
        else:
            dict[key] = 1


    def generate(self) -> str:
        described_plots = ["watchtower", "statue", "balloon", "church", "fishing_platform", "large_boat"]
        self.introduction()
        self.location()
        BlueprintDescriber(self).describe()
        for plot in self.plots:
            if plot.name == "street_building":
                StreetBuildingDescriber(self, plot).describe()
            elif plot.name in described_plots:
                loc = plot.rect.middle + self.world.build_rect.offset
                self.write(f"In the year {plot.year_built}, a {plot.name} was built. It is located at {vecString(loc)}.")
        return super().generate()
    

    def introduction(self):
        self.write(f"My name is {self.mayor.fullname}. I am the mayor of {self.world.world_data.city_name}.")
        sex = "man" if self.mayor.is_male else "woman"
        self.write(f"I am a {random.randint(30,70)} year old {sex}.")
        self.write(f"My favourite colour, and therefore the colour of the city flag, is {self.world.city_color}.")
    

    def location(self):
        self.write(f"The city of {self.world.world_data.city_name} was founded in {self.world.start_year} and has {Grammar.indefinte_article(Dictionary.positive_adjective())} location.")
        biomes = []
        for biome in self.world.world_data.biomes:
            biomes.append(Grammar.indefinte_article(biome.replace('_', ' ')))
        n_biomes = len(biomes)
        self.write(f"It is located in {Grammar.noun_counter('biome', n_biomes)}: { ', '.join(biomes) }.")
        self.write(f"Nearby cities are: { ', '.join(self.nearby_cities) }.")

    
 