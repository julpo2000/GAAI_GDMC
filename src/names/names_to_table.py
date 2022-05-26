import os
import pickle


script_dir = os.path.dirname(os.path.realpath(__file__))


def read_names(filename):
    with open(filename) as f:
        names = f.read().lower().splitlines()
        f.close()

    for i in range(len(names)):
        names[i] = '^' + names[i] + '$'

    return names

def generate_table(names):
    chance_table = {}
    for letter_range in [1,2,3,4]:
        for name in names:
            previous_letter = ''
            for letter in name:
                if len(previous_letter) != letter_range:
                    previous_letter += letter
                    continue

                if  previous_letter not in chance_table:
                    chance_table[previous_letter] = {}
                if  letter not in chance_table[previous_letter]:
                    chance_table[previous_letter][letter] = 0
                if '*' not in chance_table[previous_letter]:
                    chance_table[previous_letter]['*'] = 1
                    chance_table[previous_letter]['$'] = 1

                chance_table[previous_letter][letter] += 1
                chance_table[previous_letter]['*'] += 1

                previous_letter += letter
                previous_letter = previous_letter[-letter_range:]
    return chance_table

def names_to_table(filename):
    names = read_names(filename)
    chance_table = generate_table(names)
    dictionary_file = open(f"{script_dir}/{filename.split('.')[0]}.pkl", "wb")
    pickle.dump(chance_table, dictionary_file)
    dictionary_file.close()

# Main
names_to_table("achternamen.txt")
names_to_table("mannenvoornamen.txt")
names_to_table("vrouwenvoornamen.txt")
names_to_table("plaatsnamen.txt")
names_to_table("straatnamen.txt")
