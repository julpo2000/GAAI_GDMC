from structures.container_item.container_item_factory import *

class Dictionary:
    def get_item_name_from_generator(generator: object):
        cargo_names: dict = {
            LeatherworkerItemFactory: "leather goods",
            FarmerItemFactory: "farm goods",
            ToolItemFactory: "tools",
            ArmoryItemFactory: "armour",
            FletcherItemFactory: "fletching goods",
            FurnitureItemFactory: "furniture",
            FlowerItemFactory: "flowers",
            WoolItemFactory: "wool",
            BeekeeperItemFactory: "honey goods",
            MinerItemFactory: "mining equipment",
            WoodcutterItemFactory: "forester equipment",
            MeatItemFactory: "meat",
            FishItemFactory: "fish",
            VegetableItemFactory: "fresh produce",
        }
        return cargo_names[generator]

    def positive_adjective():
        adjectives = ["excellent", "superb", "spiffing", "magnificent", "unmatched", "fantastic", "great", "stunning", "marvellous", "awesome", "brilliant", "jolly good"]
        return np.random.choice(adjectives)

    def syn_move_house():
        options = ["came to live with us", "moved to our city", "moved over here", "settled in our town"]
        return np.random.choice(options)

    