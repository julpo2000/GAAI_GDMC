from fileinput import filename
import pickle
import sys

filename = sys.argv[1]
letter_range = 3

with open(filename) as f:
    names = f.read().lower().splitlines()
    f.close()

for i in range(len(names)):
    names[i] = '^' + names[i] + '$'

longest_name_length = len(max(names, key=len))
chance_table = {}
# print(transition_chances)

for letter_range in [1,2,3]:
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
                chance_table[previous_letter]['*'] = 0
            
            chance_table[previous_letter][letter] += 1
            chance_table[previous_letter]['*'] += 1

            previous_letter += letter
            previous_letter = previous_letter[-letter_range:]

dictionary_file = open(f"{filename.split('.')[0]}.pkl", "wb")
pickle.dump(chance_table, dictionary_file)
dictionary_file.close()
exit()

# Generate names
# letters = [ letter for letter in transition_chances[0] ]
# weights = [ transition_chances[0][letter]['*'] for letter in transition_chances[0] ]
# print(letters, weights)
# weights2 = [transition_chances[letter] for letter in weights]
# print(transition_chances[0][weights[0]])
# print(random.choices(letters, weights)[0])
