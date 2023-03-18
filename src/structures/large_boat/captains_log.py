from dataclasses import dataclass

from glm import ivec2
from language.book import Book
from language.dictionary import Dictionary
from language.grammar import Grammar
from names.generate_names import Person, generate_surname, generate_cityname
from util.range import Range
import random
from mc.worldData import WorldData
from structures.container_item.container_item_factory import *
from typing import List
from mc.legacy_functions import vecString

@dataclass
class Cargo:
    name: str
    count: int

class CaptainsLog(Book):
    date: int = 1


    def __init__(self, cargo_log, world_data, ship_position: ivec2):
        self.ship_position = ship_position
        self.cargo_log: dict[object,int] = cargo_log
        self.captain: Person = Person.get_random()
        self.shipname: str = generate_surname(Range(4,12))
        self.world_data: WorldData = world_data
        self.cargos: List[Cargo] = []
        for cargo_generator in self.cargo_log:
            cargo_name = Dictionary.get_item_name_from_generator(cargo_generator)
            count = self.cargo_log[cargo_generator]
            self.cargos.append(Cargo(name=cargo_name, count=count))
        self.title = "Captain's log"
        self.author = self.captain.fullname
        self.description = f"The voyage of HMS {self.shipname}"
        super().__init__()


    def generate(self) -> str:
        self.captains_introdution()
        for cargo in self.cargos:
            self.journey_entry(cargo)
        self.arrival_home()
        return super().generate()


    def arrival_home(self):
        self.describe_arrival_conditions(self.world_data.city_name)
        self.write(f"We are finally back home, safe and sound!")
        self.write(f"On our journey we collected the following cargo. It is now stored below decks:")
        self.newpage()
        for cargo in self.cargos:
            self.writeln(f"{Grammar.noun_counter('barrel', cargo.count)} of {cargo.name}.")
        self.newpage()


    def captains_introdution(self):
        self.write("Ahoy!")
        self.write(f"My name is {self.captain.fullname}.") 
        self.write(f"I am {random.randint(20,60)} years old.")
        self.write(f"I was born in {self.captain.city}, but nowadays I live in the city of {self.world_data.city_name}.")
        self.write(f"I am the captain of this vessel: the HMS {self.shipname}, currently located at {vecString(self.ship_position)}")
        self.write("This book logs her journey.")
        self.newpage()
        self.writeln(f"Day {self.date}:")
        self.write(f"We left the harbour of {self.world_data.city_name} on a trade mission.")
        self.newpage()





    def journey_entry(self, cargo: Cargo):
        city = generate_cityname()
        self.describe_arrival_conditions(city)
        self.write(f"The city of {city} is famous for its {Dictionary.positive_adjective()} {cargo.name}.")
        self.write(f"Thus, we stocked up on {Grammar.noun_counter('barrel', cargo.count)} of {cargo.name}.")
        self.newpage()


    def describe_arrival_conditions(self, city):
        miles = random.randint(20,70)
        speed = random.randint(4,10)
        days = 2 + int(miles / speed)
        has_delay = np.random.uniform() < 0.7
        if has_delay:
            delay = random.randint(1,3)
            if np.random.uniform() < 0.5:
                delay *= -1
            days += delay
        self.date += days

        self.writeln(f"Day {self.date}:")
        self.write(f"After a journey of {miles} nautical miles and {Grammar.noun_counter('day', days)}, we arrived at the harbour of {city}.")
        if has_delay:
            if delay > 0:
                cause = self.random_bad_cause()
                arrival_time = "later"
            else:
                cause = self.random_good_cause()
                arrival_time = "earlier"
            self.write(f"We arrived {Grammar.noun_counter('day', abs(delay))} {arrival_time} than planned due to {cause}.") 
        else:
            self.write("We arrived precisely on schedule.")
        self.newpage()


    def random_bad_cause(self):
        causes = ["a storm", "a pirate attack", "poor wind conditions", "sailing off course"]
        return np.random.choice(causes)


    def random_good_cause(self):
        causes = ["favourable wind", "excellent work by the crew", "being pulled by friendly dolphins for quite a bit", "having found a faster route"]
        return np.random.choice(causes)
