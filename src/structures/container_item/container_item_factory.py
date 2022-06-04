import numpy as np

class ContainerItemFactory:
    def generate() -> str:
        raise NotImplementedError()

class LeatherworkerItemFactory(ContainerItemFactory):
    def generate(): -> str:
        if np.random.uniform < 0.3:
            return "leather"
        if np.random.uniform < 0.3:
            return "cauldron"
        return "leather_chestplate"
