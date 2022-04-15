import pickle
import random

def random_letter(chance_table, previous_letter=None):
    while previous_letter not in chance_table:
        previous_letter = previous_letter[1:]
    letters = [ letter for letter in chance_table[previous_letter] ]
    letters.remove("*")
    weights = [ chance_table[previous_letter][letter] for letter in letters ]
    return random.choices(letters, weights)[0]

def generate_name_part(chance_table):
    name = '^'
    while name[-1] != '$':
        letter_range = random.choices([1,2,3,4], [0 if len(name) <= 4 else 5,40,100,55])[0]

        if name[-1] == ' ':
            letter_range = 4 # Word boundaries are hard
        
        if letter_range > len(name):
            letter_range = len(name)
        name += random_letter(chance_table, name[-letter_range:])

        if name[-1] == '$'and len(name[1:-1]) <= 2:
            name = name[:-1]

        if name[-2:] == ' $':
            name = name[:-1]

    return name[1:-1]

def load_files():
    surnames_file = open("achternamen.pkl", "rb")
    male_names_file = open("mannenvoornamen.pkl", "rb")
    female_names_file = open("vrouwenvoornamen.pkl", "rb")
    surnames = pickle.load(surnames_file)
    male_names = pickle.load(male_names_file)
    female_names = pickle.load(female_names_file)

    return surnames, male_names, female_names

def generate_full_name():
    surnames, male_names, female_names = load_files()
    name = ""

    first_name = None
    while not first_name or len(first_name) > 12:
        if random.random() < 0.5:
            first_name = generate_name_part(male_names)
        else:
            first_name = generate_name_part(female_names)

    surname = None
    while not surname or len(surname) > 16:
        surname = generate_name_part(surnames)
    return f"{first_name} {surname}".title()
    
# Main
for i in range(100):
    print(generate_full_name())
