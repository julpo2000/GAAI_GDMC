from gdpc.minecraft_tools import signBlock
from gdpc.block import Block
from mc.worldData import WorldData
from agents.plot import Plot, Road

def get_house_sign(road: Road, plot: Plot, world_data: WorldData, wood: str) -> Block:
    road_name = road.name
    house_number = plot.house_number
    return signBlock(f"{wood}", wall=True, facing= "north",
                     line1=world_data.city_name, line2=f"{road_name} {house_number}",
                     line3="family name:", line4=plot.family_name
                     )
