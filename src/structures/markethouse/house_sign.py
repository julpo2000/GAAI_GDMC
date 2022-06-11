from mc.nbt_util import sign_nbt
from mc.block import Block
from mc.worldData import WorldData
from agents.plot import Plot, Road

def get_house_sign(road: Road, plot: Plot, world_data: WorldData, wood: str) -> Block:
    road_name = road.name
    house_number = plot.house_number
    nbt = sign_nbt(line1=world_data.city_name, line2=f"{road_name} {house_number}", line3=f"familiy name:", line4=plot.family_name)
    return Block(f"{wood}_wall_sign", facing="north", nbt=nbt)
