from dataclasses import dataclass
import os
import pickle
import random

from util.range import Range


####################################################################################################


script_dir = os.path.dirname(os.path.realpath(__file__))

_name_chance_table_dict = {}

def init():
    for filename in ["mannenvoornamen", "vrouwenvoornamen", "achternamen", "plaatsnamen", "straatnamen"]:
        with open(f"{script_dir}/{filename}.pkl", "rb") as names_file:
            _name_chance_table_dict[filename] = pickle.load(names_file)
init()


####################################################################################################


@dataclass
class Person:
    firstname: str
    surname: str
    city: str
    street: str
    number: int
    is_male: bool

    @property
    def fullname(self) -> bool:
        return self.firstname + " " + self.surname

    @staticmethod
    def get_random() -> 'Person':
        surname = generate_surname()
        city = generate_cityname()
        street = generate_streetname()
        number = random.randint(1,99)
        is_male = bool(random.getrandbits(1))
        firstname = generate_firstname(is_male=is_male)
        return Person(firstname, surname, city, street, number, is_male)

    def __str__(self):
        return f"{self.firstname} {self.surname} from {self.city}, {self.street} {self.number}"



def generate_firstname(length: Range = Range(3,12), is_male: bool = None):
    if is_male is None:
        is_male = bool(random.getrandbits(1))
    if is_male:
        firstname = generate_from_file("mannenvoornamen", length)
    else:
        firstname = generate_from_file("vrouwenvoornamen", length)
    return firstname

def generate_surname(length: Range = Range(4,14)):
    return generate_from_file("achternamen", length)


def generate_cityname(length: Range = Range(6,15)):
    return generate_from_file("plaatsnamen", length)


def generate_streetname(length: Range = Range(6,12)):
    return generate_from_file("straatnamen", length)


def generate_from_file(filename: str, length: Range):
    chance_table = _name_chance_table_dict[filename]
    name = None
    while not name or len(name) > length.max or len(name) < length.min:
        name = generate_name_part(chance_table)
    return name.title()


def generate_name_part(chance_table):
    name = '^'
    while name[-1] != '$':
        letter_range = random.choices([2,3,4], [40,100,55])[0]

        if name[-1] == ' ':
            letter_range = 4 # Word boundaries are hard

        if letter_range > len(name):
            letter_range = len(name)
        name += random_letter(chance_table, name[-letter_range:])

    return name[1:-1].rstrip()


def random_letter(chance_table, previous_letter):
    while previous_letter not in chance_table:
        previous_letter = previous_letter[1:]

    letters = list(chance_table[previous_letter])
    letters.remove("*")

    weights = [chance_table[previous_letter][letter] for letter in letters]
    return random.choices(letters, weights)[0]
