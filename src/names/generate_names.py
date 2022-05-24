import os
import pickle
import random


script_dir = os.path.dirname(os.path.realpath(__file__))


def random_letter(chance_table, previous_letter=None):
    while previous_letter not in chance_table:
        previous_letter = previous_letter[1:]
    letters = [ letter for letter in chance_table[previous_letter] ]
    letters.remove("*")
    weights = [ chance_table[previous_letter][letter] for letter in letters ]
    return random.choices(letters, weights)[0]

def generate_name_part(chance_table, min_length=2):
    name = '^'
    while name[-1] != '$':
        letter_range = random.choices([2,3,4], [40,100,55])[0]

        if name[-1] == ' ':
            letter_range = 4 # Word boundaries are hard

        if letter_range > len(name):
            letter_range = len(name)
        name += random_letter(chance_table, name[-letter_range:])

        if name[-1] == '$'and len(name[1:-1]) <= min_length:
            name = name[:-1]

        if name[-2:] == ' $':
            name = name[:-1]

    return name[1:-1]


def generate_full_name():
    if random.random() < 0.5:
        first_name = generate_from_file("mannenvoornamen", 12)
    else:
        first_name = generate_from_file("vrouwenvoornamen", 12)
    surname = generate_from_file("achternamen", 14)
    return f"{first_name} {surname}".title()

def generate_from_file(filename, max_length, min_length=2):
    names_file = open(f"{script_dir}/{filename}.pkl", "rb")
    names = pickle.load(names_file)
    name = None
    while not name or len(name) > max_length:
        name = generate_name_part(names,min_length)
    return name.title()

def generate_person():
    name = generate_full_name()
    city = generate_from_file("plaatsnamen", 14,4)
    street = generate_from_file("straatnamen", 14,5)
    number = random.randint(1,99)
    return f"{name} woonachtig te {city}, {street} {number}"

def generate_streetname():
    return generate_from_file("straatnamen", 14,5)

def generate_cityname():
    return generate_from_file("plaatsnamen", 14,6)

if __name__ == '__main__':
    for i in range(100):
        print(generate_person())
