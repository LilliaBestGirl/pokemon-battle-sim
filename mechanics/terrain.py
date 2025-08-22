from utils.enums_data import Environment

class Terrain:
    name = ""
    environment = None

    def __init__(self, turns_active):
        self.turns_active = turns_active

    def on_turn_end(self):
        self.turns_active -= 1
        if self.turns_active <= 0:
            print(f"{self.name} subsided")
            return True
        return False
    
class ElectricTerrain(Terrain):
    name = "Electric Terrain"
    environment = Environment.ELECTRIC_TERRAIN

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class GrassyTerrain(Terrain):
    name = "Grassy Terrain"
    environment = Environment.GRASSY_TERRAIN

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class MistyTerrain(Terrain):
    name = "Misty Terrain"
    environment = Environment.MISTY_TERRAIN

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class PsychicTerrain(Terrain):
    name = "Psychic Terrain"
    environment = Environment.PSYCHIC_TERRAIN

    def __init__(self, turns_active=5):
        super().__init__(turns_active)