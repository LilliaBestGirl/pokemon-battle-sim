from mechanics.terrain import Terrain
from core.pokemon import Pokemon
from utils.rules import TERRAIN_EFFECTS

class TerrainManager:
    def __init__(self, owner):
        self.terrain: Terrain | None = None
        self.terrain_counter: int = 0
        self.owner = owner

    def set_terrain(self, terrain_class: Terrain, user: Pokemon):
        if terrain_class.name == getattr(self.terrain, "name", ""):
            return
        
        duration = 8 if user.held_item == "Terrain Extender" else 5
        self.terrain = terrain_class(turns_active=duration)
        print(f"{self.terrain.name} became active!")

    def on_turn_end(self):
        if self.terrain_counter > 0:
            self.terrain_counter -= 1

            if self.terrain_counter == 0:
                print(f"{self.terrain.name} subsided.")
                self.terrain = None

    def remove_terrain(self):
        print(f"{self.terrain.name} was terminated!")
        self.terrain = None
        self.terrain_counter = 0