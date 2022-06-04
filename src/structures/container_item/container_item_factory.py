import numpy as np
import random

class ContainerItemFactory:
    items: dict

    @classmethod
    def generate(cls) -> str:
        return random.choices(list(cls.items.keys()), list(cls.items.values()))


class LeatherworkerItemFactory(ContainerItemFactory):
    items = {
        "leather" : 3,
        "cauldron" : 1,
        "leather_chestplate" : 1,
    }
