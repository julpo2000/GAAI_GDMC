class Agent:
    

    def __init__(self):
        pass


    def step(self):
        pass


    def try_build(self, size):
        potential_locations = self.world.generate_locations(size, type(self))
        if len(potential_locations) == 0:
            return False
        location_score = [self.evaluate_location(loc) for loc in potential_locations]
        max_score = max(location_score)
        max_index = location_score.index(max_score)
        final_location = potential_locations[max_index]
        self.world.buildings.append(final_location)
        return True
    
    def evaluate_location(self, locations):
        pass