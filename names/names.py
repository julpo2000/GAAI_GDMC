from fileinput import filename
import sys
import random

filename = sys.argv[1]
letter_range = 3

with open(filename) as f:
    names = f.read().lower().splitlines()
    f.close()

for i in range(len(names)):
    names[i] = names[i] + '.'

longest_name_length = len(max(names, key=len))
transition_chances = [ {} for i in range(longest_name_length-letter_range)]
# print(transition_chances)

for name in names:
    previous_letter = ''
    for i, letter in enumerate(name):
        if len(previous_letter) != letter_range:
            previous_letter += letter
            continue

        if  previous_letter not in transition_chances[i-letter_range]:
            transition_chances[i-letter_range][previous_letter] = {}
        if  letter not in transition_chances[i-letter_range][previous_letter]:
            transition_chances[i-letter_range][previous_letter][letter] = 0
        if '*' not in transition_chances[i-letter_range][previous_letter]:
            transition_chances[i-letter_range][previous_letter]['*'] = 0
        
        transition_chances[i-letter_range][previous_letter][letter] += 1
        transition_chances[i-letter_range][previous_letter]['*'] += 1

        previous_letter += letter
        previous_letter = previous_letter[-letter_range:]

# print(transition_chances[0]['va'])

# Generate names
letters = [ letter for letter in transition_chances[0] ]
weights = [ transition_chances[0][letter]['*'] for letter in transition_chances[0] ]
# print(letters, weights)
# weights2 = [transition_chances[letter] for letter in weights]
# print(transition_chances[0][weights[0]])
# print(random.choices(letters, weights)[0])

def random_letter(length, previous_letter=None):
    if previous_letter is None:
        # First letter
        letters = [ letter for letter in transition_chances[length] ]
        weights = [ transition_chances[length][letter]['*'] for letter in letters ]
        return random.choices(letters, weights)[0]
    else:
        letters = [ letter for letter in transition_chances[length-1][previous_letter] ]
        letters.remove("*")
        weights = [ transition_chances[length-1][previous_letter][letter] for letter in letters ]
        return random.choices(letters, weights)[0]

for i in range(10):
    previous_letter = ''
    name = ''
    length = -1
    while '.' not in previous_letter:
        length += 1
        if len(previous_letter) != letter_range:
            previous_letter = random_letter(0)
            name += previous_letter[0]
            continue
        
        letter = random_letter(length, previous_letter)
        previous_letter += letter
        previous_letter = previous_letter[1:]
        if '.' in previous_letter:  
            name += previous_letter[:-1]
        else:
            name += previous_letter[0]

    print(name)
