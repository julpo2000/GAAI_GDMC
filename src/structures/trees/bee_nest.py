from gdpc.block import Block
from gdpc.editor import Editor

def get_bee_nest() -> Block:
    bee = '{EntityData:{id:"minecraft:bee"}}'
    
    nbt = "{" + f"Bees:[{bee},{bee},{bee}]" + "}"
    return Block("bee_nest", states={"facing": "north"}, data=nbt)
