from dataclasses import dataclass
from gdpc.toolbox import writeBook
from names.generate_names import Person, generate_surname, generate_cityname
from util.range import Range
import random
from mc.worldData import WorldData
from structures.container_item.container_item_factory import *
from typing import List

@dataclass
class Cargo:
    name: str
    count: int

class CaptainsLog:
    book: str = ""
    date: int = 1

    def __init__(self, cargo_log, world_data):
        self.cargo_log: dict[object,int] = cargo_log
        self.captain: Person = Person.get_random()
        self.shipname: str = generate_surname(Range(4,12))
        self.world_data: WorldData = world_data
        self.cargos: List[Cargo] = []
        for cargo_generator in self.cargo_log:
            cargo_name = self.get_cargo_name_from_generator(cargo_generator)
            count = self.cargo_log[cargo_generator]
            self.cargos.append(Cargo(name=cargo_name, count=count))

    def compose_log(self):
        self.captains_introdution()
        for cargo in self.cargos:
            self.journey_entry(cargo)
        self.arrival_home()
        self.remove_invalid_chars()
        formatted_book = writeBook(self.book, title="Captain's log", author=self.captain.fullname, description=f"The voyage of HMS {self.shipname}")
        # TODO remove godawful final page
        return formatted_book

    def arrival_home(self):
        self.describe_arrival_conditions(self.world_data.city_name)
        self.write(f"We are finally back home, safe and sound!")
        self.write(f"On our journey we collected the following cargo. It is now stored below decks:")
        self.newpage()
        for cargo in self.cargos:
            self.writeln(f"{self.pluraliser('barrel', cargo.count)} of {cargo.name}.")
        self.newpage()

    def remove_invalid_chars(self):
        self.book = self.book.replace("'", "")

    def writeln(self, text):
        self.book += f"{text}\n"

    def write(self, text):
        self.book += f"{text} "

    def newpage(self):
        self.book += "\f"


    def captains_introdution(self):
        self.write("Ahoy!")
        self.write(f"My name is {self.captain.fullname}.") 
        self.write(f"I am {random.randint(20,60)} years old.")
        self.write(f"I was born in {self.captain.city}, but nowadays I live in the city of {self.world_data.city_name}.")
        self.write(f"I am the captain of this vessel: the HMS {self.shipname}. This book logs her journey.")
        self.newpage()
        self.writeln(f"Day {self.date}:")
        self.write(f"We left the harbour of {self.world_data.city_name} on a trade mission.")
        self.newpage()


    def get_cargo_name_from_generator(self, generator: object):
        cargo_names: dict = {
            LeatherworkerItemFactory: "leather goods",
            FarmerItemFactory: "farm goods",
            ToolItemFactory: "tools",
            ArmoryItemFactory: "armour",
            FletcherItemFactory: "fletching goods",
            FurnitureItemFactory: "furniture",
            FlowerItemFactory: "flowers",
            WoolItemFactory: "wool",
            BeekeeperItemFactory: "honey goods",
            MinerItemFactory: "mining equipment",
            WoodcutterItemFactory: "forester equipment",
            MeatItemFactory: "meat",
            FishItemFactory: "fish",
            VegetableItemFactory: "fresh produce",
        }
        return cargo_names[generator]


    def positive_adjective(self):
        adjectives = ["excellent", "superb", "spiffing", "magnificent", "unmatched"]
        return np.random.choice(adjectives)


    def pluraliser(self, word, count):
        if (count == 1):
            return f"{count} {word}"
        return f"{count} {word}s"
            

    def journey_entry(self, cargo: Cargo):
        city = generate_cityname()
        self.describe_arrival_conditions(city)
        self.write(f"The city of {city} is famous for its {self.positive_adjective()} {cargo.name}.")
        self.write(f"Thus, we stocked up on {self.pluraliser('barrel', cargo.count)} of {cargo.name}.")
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
        self.write(f"After a journey of {miles} nautical miles and {self.pluraliser('day', days)}, we arrived at the harbour of {city}.")
        if has_delay:
            if delay > 0:
                cause = self.random_bad_cause()
                arrival_time = "later"
            else:
                cause = self.random_good_cause()
                arrival_time = "earlier"
            self.write(f"We arrived {self.pluraliser('day', abs(delay))} {arrival_time} than planned due to {cause}.") 
        else:
            self.write("We arrived precisely on schedule.")
        self.newpage()


    def random_bad_cause(self):
        causes = ["a storm", "a pirate attack", "poor wind conditions", "sailing off course"]
        return np.random.choice(causes)


    def random_good_cause(self):
        causes = ["favourable wind", "excellent work by the crew", "being pulled by friendly dolphins for quite a bit", "having found a faster route"]
        return np.random.choice(causes)
