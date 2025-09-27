from __future__ import annotations
from typing import TYPE_CHECKING
from math import ceil
from moves.base import NonDamagingMove
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

@register_move("ingrain")
class Ingrain(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.battle_flags.has_effect("ingrain"):
            print("But it failed!")
            return
        
        attacker.battle_flags.add_effect("ingrain")
        attacker.battle_flags.add_effect("trapped")
        print(f"{attacker.name} planted its roots!")

@register_move("aqua-ring")
class AquaRing(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.battle_flags.has_effect("aqua_ring"):
            print("But it failed!")
            return
        
        attacker.battle_flags.add_effect("aqua_ring")
        print(f"Rings of water surrounds {attacker.name}!")

# * Soft-Boiled
class HealingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if attacker.stats.current_hp == attacker.stats.max_hp:
            print(f"{attacker.name}'s HP is full!")
            return
        
        if not attacker.battle_flags.timed_flags["heal_block"]["active"]:
            target = attacker if self.target == "self" else defender

            heal_amount = target.stats.max_hp // 2
            target.stats.current_hp = min(target.stats.max_hp, target.stats.current_hp + heal_amount)

            print(f"{target.name} restored its HP!")
        else:
            print(f"But it failed!")

# * Synthesis, Morning Sun, Moonlight
class WeatherHealingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

    def get_healing_fraction(self, weather):
        from utils.rules import WEATHER_EFFECTS

        if not weather:
            return 0.5
        
        weather_effects = WEATHER_EFFECTS.get(weather.name, {})
        weather_rules = weather_effects.get("weather_rules", {})

        if self.name in weather_rules.get("boosted_healing_moves", []):
            return 2 / 3
        elif self.name in weather_rules.get("nerfed_healing_moves", []):
            return 0.25

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.stats.current_hp == attacker.stats.max_hp:
            print(f"{attacker.name}'s HP is full!")
            return

        if not attacker.battle_flags.timed_flags["heal_block"]["active"]:
            weather = battle.weather_manager.weather
            fraction = self.get_healing_fraction(weather)
            heal_amount = ceil(attacker.stats.max_hp * fraction)
            attacker.stats.current_hp = min(attacker.stats.max_hp, attacker.stats.current_hp + heal_amount)

            print(f"{attacker.name} restored its HP!")
        else:
            print("But it failed!")

class Purify(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if not defender.status.status:
            print("But it failed!")
            return
        
        defender.status.status = None
        heal_amount = defender.stats.max_hp // 2
        defender.stats.current_hp = min(defender.stats.max_hp, defender.stats.current_hp + heal_amount)
        print(f"{defender.name} was healed {heal_amount} HP!")