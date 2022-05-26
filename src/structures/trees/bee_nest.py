from mc.block import Block
from mc.interface import Interface

def get_bee_nest() -> Block:
    bee = '{EntityData:{id:"minecraft:bee"}}'
    
    nbt = f"Bees:[{bee},{bee},{bee}]"
    return Block("bee_nest", facing="north", nbt=nbt)