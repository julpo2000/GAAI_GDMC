from enum import Enum

class Case(Enum):
    NOM = 1,
    GEN = 2,
    OBJ = 3,

class Grammar:
    def noun_counter(singular: str, count: int, plural: str = None) -> str:
        if plural is None:
            plural = f"{singular}s"
        if (count == 1):
            return f"{count} {singular}"
        if (count == 0):
            return f"no {plural}"
        return f"{count} {plural}"


    def to_be(number: int) -> str:
        if (number == 1):
            return "is"
        return "are"


    def indefinte_article(word: str) -> str:
        vowels = ['a', 'i', 'u', 'e', 'o']
        if word[0] in vowels:
            return f"an {word}"
        return f"a {word}"


    def pronoun(is_male: bool, case=Case.NOM):
        male_pronouns = {
            Case.NOM : "he",
            Case.GEN : "his",
            Case.OBJ : "him",
        }
        female_pronouns = {
            Case.NOM : "she",
            Case.GEN : "her",
            Case.OBJ : "her",
        }
        if is_male:
            return male_pronouns[case]
        return female_pronouns[case]

    