from util.range import Range

from .a_star import AStarRoadPath
from .road_agent import RoadAgent
from .plot import Road
from .road_extender_agent import RoadExtenderAgent
from .road_util import find_closest_road_node, generate_road_pieces_from_path


class RoadSpecialAgent(RoadAgent):
    def __init__(self, world, start_step: int, extension_range: Range, max_exploration_distance=200, min_exploration_distance=50, minimum_eval=0):
        super().__init__(world)
        self.max_exploration_distance = max_exploration_distance
        self.min_exploration_distance = min_exploration_distance
        self.minimum_eval = minimum_eval
        self.extension_range = extension_range
        self.start_step = start_step

    def step(self, n):
        if n % 5 != 0 or n < self.start_step + 1:
            return

        size = 20
        cool_spots = self.world.world_data.get_good_build_locations(size=size, step_resolution=10, margin=5, top_n=200)

        for spot in cool_spots:
            location = spot[0]
            if spot[1] / size**2 < -0.03:  # minumum eval the spot should have to be worth expending to
                continue

            if self.world.plot_map.map[location.x, location.y]:
                continue
            closest_road, closest_node, closest_distance, is_head_node, is_new_road = find_closest_road_node(self.world, location)

            if self.max_exploration_distance > closest_distance > self.min_exploration_distance:
                result = self.extend_road_to_location(location, closest_road, closest_node, is_head_node, is_new_road)
                if result:
                    return
                else:
                    continue

    def extend_road_to_location(self, location, closest_road, closest_node, is_head_node, is_new_road, bulldoze=True,
                                inter_city_road=False, average_road_length=15, soft_avoid_map=None):

        avoid_plots = False if inter_city_road else False
        AStarAgent = AStarRoadPath(road_map=self.world.road_map.map, building_map=self.world.plot_map.map,
                                   world_data=self.world.world_data,
                                   start=closest_node, goal=location, width=closest_road.width,
                                   avoid_roads=False, avoid_plots=avoid_plots, diagonal=True,
                                   soft_avoid_map=soft_avoid_map)
        path = AStarAgent.get_path()

        if path is None:
            print("no A* path found")
            return False

        road_pieces, all_pixels = generate_road_pieces_from_path(path, closest_road.width,
                                                                 start_from_head=is_head_node,
                                                                 world_data=self.world.world_data,
                                                                 average_road_length=average_road_length)

        if inter_city_road:
            return Road(id=len(self.world.roads) + 1, width=closest_road.width, road_pieces=road_pieces)

        if not self.collides(all_pixels, bulldoze=bulldoze):
            self.world.process_new_road_pixels(all_pixels)

            if is_new_road:
                road = Road(id=len(self.world.roads) + 1, width=closest_road.width, road_pieces=road_pieces)
                new_agent = RoadExtenderAgent(self.world, extension_range=self.extension_range,
                                              nodes=None, pixels=all_pixels,
                                              road_width=closest_road.width, minimum_eval=self.minimum_eval,
                                              road=road)
                self.world.road_agents.append(new_agent)
            else:
                if is_head_node:
                    for piece in road_pieces:
                        closest_road.road_pieces.append(piece)
                else:
                    for piece in road_pieces:
                        closest_road.road_pieces.insert(0, piece)

            return True
        return False


