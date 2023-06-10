from gdpc import lookup
from gdpc.lookup import DYE_COLORS, variate, OVERWORLD_SOILS, MINERAL_BLOCKS, OVERWORLD_ORES, IGNEOUS, OBSIDIAN_BLOCKS, \
    COBBLESTONES, INFESTED, RAW_SANDSTONES, STONE_TYPES, BASALT_BLOCKS, SPREADING_DIRTS, GRANULARS, RIVERBED_SOILS, \
    STRUCTURE_BLOCKS, LIGHTS, UI_BLOCKS, SWITCHES, RAILS, SENSORS, REDSTONE, CREATIVE_ONLY, VILLAGE_BLOCKS, \
    INTERACTABLE_BLOCKS, BEE_NESTS, BANNERS, SLIMELIKES, BARKED_WOODS, STRIPPED_TRUNKS, FIRE_TYPES, LANTERNS, \
    FARMLAND_CROPS, FLOWER_POTS, OVERWORLD_GENERATED_STRUCTURE_BLOCKS, INFESTED_STONE_BRICKS, \
    GENERATED_STRUCTURE_BLOCKS, TORCHES
from gdpc.lookup import STONES, TERRACOTTAS

# # stones
NATURAL_TERRACOTTA_COLORS = {"white", "orange", "yellow", "light_gray", "brown", "red"}
NATURAL_TERRACOTTAS = variate({None, } | set(NATURAL_TERRACOTTA_COLORS), "terracotta")
#
#
# NATURAL_INFESTED_STONE = variate(STONE_TYPES, "infested", isPrefix=True)
#
# NATURAL_OVERWORLD_STONES = {"minecraft:stone", } | IGNEOUS | {"minecraft:obsidian"} \
#                    | COBBLESTONES | NATURAL_INFESTED_STONE | RAW_SANDSTONES | NATURAL_TERRACOTTAS
#
# NETHER_STONES = {"minecraft:blackstone", "minecraft:ancient_debris", }
# END_STONES = {"minecraft:end_stone", }
#
# # soils
# NATURAL_DIRTS = {"minecraft:coarse_dirt", "minecraft:dirt", "minecraft:podzol", } | SPREADING_DIRTS
# NATURAL_OVERWORLD_SOILS = NATURAL_DIRTS | GRANULARS | RIVERBED_SOILS
#
#
#
# NATURAL_OVERWORLD_TERRAIN = OVERWORLD_ORES | NATURAL_OVERWORLD_SOILS | NATURAL_OVERWORLD_STONES
#
# print(NATURAL_OVERWORLD_TERRAIN)

TORCHES = variate(FIRE_TYPES, "torch") | variate(FIRE_TYPES, "wall_torch")
BANNERS = variate(DYE_COLORS, "banner") | variate(DYE_COLORS, "wall_banner")


ARTIFICIAL_LIGHTS = {"minecraft:end_rod", "minecraft:jack_o_lantern", "minecraft:sea_lantern", }\
                    | TORCHES | LANTERNS

ARTIFICIAL_WOODS = STRIPPED_TRUNKS | BARKED_WOODS
ARTIFICIAL_DIRTS = {"minecraft:dirt_path", "minecraft:farmland", }
ARTIFICIAL_PLANTS = FARMLAND_CROPS | FLOWER_POTS | {"minecraft:carved_pumpkin", }
ARTIFICIAL_CLIMBABLE = {"minecraft:ladder", "minecraft:scaffolding", }


NATURAL_TERRACOTTA_COLORS = {"white", "orange", "yellow", "light_gray", "brown", "red"}
NATURAL_TERRACOTTAS = variate({None, } | set(NATURAL_TERRACOTTA_COLORS), "terracotta")


ARTIFICIAL_BUILDING_BLOCKS = (STRUCTURE_BLOCKS | ARTIFICIAL_WOODS | SLIMELIKES | MINERAL_BLOCKS
                              | INFESTED_STONE_BRICKS | {"minecraft:polished_basalt", })\
                             - ({"minecraft:red_sandstone", "minecraft:sandstone"} | NATURAL_TERRACOTTAS)


ARTIFICIAL_INTERACTABLE_BLOCKS = INTERACTABLE_BLOCKS - BEE_NESTS

ARTIFICIAL_UTILITY_BLOCKS = ARTIFICIAL_INTERACTABLE_BLOCKS | ARTIFICIAL_LIGHTS | RAILS | REDSTONE | ARTIFICIAL_CLIMBABLE\
                            | ARTIFICIAL_PLANTS | ARTIFICIAL_DIRTS

ARTIFICIAL = ARTIFICIAL_BUILDING_BLOCKS | ARTIFICIAL_UTILITY_BLOCKS | CREATIVE_ONLY




