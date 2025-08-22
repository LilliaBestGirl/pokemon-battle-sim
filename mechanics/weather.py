
# * Base class
class Weather:
    name = ""

    def __init__(self, turns_active):
        self.turns_active = turns_active

    def on_turn_end(self):
        self.turns_active -= 1
        if self.turns_active <= 0:
            print(f"{self.name} subsided")
            return True
        return False
    
class HarshSunlight(Weather):
    name = "Harsh Sunlight"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Rain(Weather):
    name = "Rain"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Sandstorm(Weather):
    name = "Sandstorm"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

    def on_turn_end(self, battle):
        active_pokemon = battle.get_all_active_pokemon().sort(key=lambda x: x.stats.speed, reverse=True)

        for pokemon in active_pokemon:
            if not any(t in ["Rock", "Ground", "Steel"] for t in pokemon.types) or not any(ability in ["Sand Force", "Sand Rush", "Sand Veil"] for ability in pokemon.ability) or pokemon.held_item == "Safety Goggles":
                pokemon.stats.current_hp -= pokemon.stats.max_hp // 16

        super().on_turn_end()

class Hail(Weather):
    name = "Hail"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

    def on_turn_end(self, battle):
        active_pokemon = battle.get_all_active_pokemon().sort(key=lambda x: x.stats.speed, reverse=True)

        for pokemon in active_pokemon:
            if not "Ice" in pokemon.types or not any(ability in ["Forecast", "Ice Body", "Snow Cloak", "Slush Rush", "Ice Face"] for ability in pokemon.ability) or pokemon.held_item == "Safety Goggles":
                pokemon.stats.current_hp -= pokemon.stats.max_hp // 16
        
        super().on_turn_end()

class Snow(Weather):
    name = "Snow"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class ExtremelyHarshSunlight(Weather):
    name = "Extremely Harsh Sunlight"

    def __init__(self, turns_active=None):
        super().__init__(turns_active)

class HeavyRain(Weather):
    name = "Heavy Rain"

    def __init__(self, turns_active=None):
        super().__init__(turns_active)