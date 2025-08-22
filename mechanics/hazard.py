from utils.data import TYPE_EFFECTIVENESS
from core.status import Poison, BadlyPoisoned
from core.effects import apply_status

class Hazard:
    message = ""
    def __init__(self, name):
        self.name = name
        self.is_layered = False

    def add_layer(self):
        raise NotImplementedError("Function will be implemented by its subclasses")

    def get_type_multiplier(self, type, defender_types):
        multiplier = 1.0
        for dtype in defender_types:
            effectiveness = TYPE_EFFECTIVENESS.get(type, {}).get(dtype, 1.0)
            multiplier *= effectiveness
        return multiplier

    def on_pokemon_switch_in(self, pokemon, battle):
        raise NotImplementedError("Function will be implemented by its subclasses")
    
class StealthRock(Hazard):
    message = "Pointed stones were scattered around the battlefield!"
    def __init__(self):
        super().__init__("Stealth Rock")

    def on_pokemon_switch_in(self, pokemon, battle):
        multiplier = self.get_type_multiplier("Rock", pokemon.types)
        damage_fraction = 0.125 * multiplier
        damage = int(pokemon.stats.max_hp * damage_fraction)

        if damage >= 0:
            pokemon.take_damage(damage)
            print(f"{pokemon.name} was hurt by {self.name}")

class Spikes(Hazard):
    message = "A layer of spikes was scattered around the battlefield!"
    def __init__(self, layers=1):
        super().__init__("Spikes")

        self.layers = min(layers, 3)

    is_layered = True

    def add_layer(self):
        if self.layers < 3:
            self.layers += 1
        else:
            print("But it failed!")

    def on_pokemon_switch_in(self, pokemon, battle):
        if "Flying" in pokemon.types:
            return
        
        damage_per_layer = {
            1: 0.125,
            2: 0.166,
            3: 0.25
        }
        damage = int(pokemon.stats.max_hp * damage_per_layer[self.layers])
        if damage > 0:
            pokemon.take_damage(damage)
            print(f"{pokemon.name} was hurt by {self.name}!")

class ToxicSpikes(Hazard):
    message = "A layer of toxic spikes was scattered around the battlefield!"
    def __init__(self, layers=1):
        super().__init__("Toxic Spikes")

        self.layers = min(layers, 2)

    is_layered = True

    def add_layer(self):
        if self.layers < 2:
            self.layers += 1
        else:
            print("But it failed!")

    def on_pokemon_switch_in(self, pokemon, battle):
        if "Poison" in pokemon.types:
            battle.hazard_manager.remove_toxic_spikes(pokemon.trainer)
            print(f"{pokemon.name} absorbed the {self.name}!")
            return

        if any(t in ["Poison", "Steel", "Flying"] for t in pokemon.types):
            return
        
        status_per_layer = {
            1: Poison(),
            2: BadlyPoisoned(),
        }
        if pokemon.status is None:
            apply_status(pokemon, pokemon, status_per_layer[self.layers])

class StickyWeb(Hazard):
    message = "A sticky web was scattered around the battlefield!"
    def __init__(self):
        super().__init__("Sticky Web")

    def on_pokemon_switch_in(self, pokemon, battle):
        if not pokemon.is_grounded:
            return
        
        print(f"{pokemon.name} was caught in a sticky web!")
        pokemon.modify_stats("spd", -1)

class SharpSteel(Hazard):
    message = "Sharp Steel was scattered around the battlefield!"
    # * Sharp Steel can only be set through G-Max Copperajah's G-Max Steelsurge
    def __init__(self):
        super().__init__("Sharp Steel")

    def on_pokemon_switch_in(self, pokemon, battle):
        multiplier = self.get_type_multiplier("Steel", pokemon.types)
        damage_fraction = 0.125 * multiplier
        damage = int(pokemon.stats.max_hp * damage_fraction)

        print(f"{pokemon.name} was hurt by {self.name}!")
        pokemon.take_damage(damage)
