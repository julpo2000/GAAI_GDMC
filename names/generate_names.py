import pickle
import random

def random_letter(chance_table, previous_letter=None):
    if previous_letter is None:
        # First letter
        letters = [ letter for letter in chance_table ]
        weights = [ chance_table[letter]['*'] for letter in letters ]
        return random.choices(letters, weights)[0]
    else:
        while previous_letter not in chance_table:
            previous_letter = previous_letter[1:]
        letters = [ letter for letter in chance_table[previous_letter] ]
        letters.remove("*")
        weights = [ chance_table[previous_letter][letter] for letter in letters ]
        return random.choices(letters, weights)[0]

def generate_name_part(chance_table):
    name = '^'
    while name[-1] != '$':
        letter_range = random.choices([1,2,3], [0 if len(name) <= 3 else 1,4,1000])[0]
        if letter_range > len(name):
            letter_range = len(name)
        name += random_letter(chance_table, name[-letter_range:])

        if (name[-1] == '$' or name[-2:] == ' $') and len(name[1:-1]) <= 3:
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
    if random.random() < 0.5:
        name += generate_name_part(male_names)
    else:
        name += generate_name_part(female_names)

    name += " "
    name += generate_name_part(surnames)
    return name.title()
    


for i in range(100):
    print(generate_full_name())
