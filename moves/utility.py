from math import ceil
from random import random, choice
from moves.base import NonDamagingMove
from core.damage import does_move_hit
from core.effects import apply_status, boost_or_drop_stat
from utils.rules import WEATHER_EFFECTS

# * Protect, King's Shield, Spiky Shield, etc.
class ProtectionMove(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False
    
    def __init__(
            self, name, move_type, category, pp,
            priority, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def success(self, attacker):
        protect_counter = attacker.battle_flags.protect_counter
        success_chance = 1 / (2 ** protect_counter)

        success_chance = max(success_chance, 1/128)

        if random() >= success_chance:
            return False
        
        return True
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if self.success(attacker):
            attacker.battle_flags.protected = True
            attacker.battle_flags.active_protect_move = self
            attacker.battle_flags.protect_counter += 1
        else:
            print("But it failed!")

# * Toxic, Thunder Wave, Will-O-Wisp, etc.
class StatusApplyingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None,
            status_condition=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.status_condition = status_condition

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if does_move_hit(attacker, defender, self):
            if defender.status is not None:
                apply_status(attacker, defender, self.status_condition)
            else:
                print("But it failed!")

# * Swords Dance, Growl, Scary Face, etc.
class StatChangingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.stats = stats or {}

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if does_move_hit(attacker, defender, self) or target == "self":
            target = attacker if self.target == "self" else defender
            for stat, amount in self.stats.items():
                boost_or_drop_stat(target, stat, amount)
        else:
            print("But it missed!")

# * Block and Mean Look
class TrappingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        defender.battle_flags.cannot_switch = True
        print(f"{defender.name} can no longer escape!")

# * Sunny Day, Rain Dance, Sandstorm, Hail
class WeatherSettingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, weather=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
        self.weather = weather

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        battle.weather_manager.set_weather(self.weather, attacker)

# * Electric, Psychic, Misty, and Grassy Terrain
class TerrainSettingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, terrain=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases)
        
        self.terrain = terrain

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if self.terrain == battle.terrain_manager.terrain:
            print("But it failed!")
            return

        print(f"{attacker.name} set up {self.name}!")
        battle.terrain_manager.set_terrain(self.terrain, attacker)

# * Trick Room, Magic Room, and Wonder Room
class RoomSettingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, room=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.room = room

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        battle.turn_manager.set_room(self.room)

# * Stealth Rock, Spikes, Toxic Spikes, Sticky Web, Sharp Steel (G-Max Steelsurge)
class HazardSettingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, hazard=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.hazard = hazard

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        battle.hazard_manager.set_hazard(self.hazard, attacker)

# * Reflect, Light Screen, Aurora Veil, Safeguard
class ScreenMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, screen=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.screen = screen

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        battle.screen_manager.set_screens(self.screen, attacker)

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
            target.stats.current_hp = min(target.stats.max_hp, int(target.stats.current_hp + heal_amount))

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

# * Taunt, Heal Block
class TimedFlagMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None,
            flag=None, counter=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.flag: str = flag
        self.counter: int = counter

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        """
            * These moves are applied similarly, setting the active and counter of the corresponding flag
            * If the flag is already active, the move fails
            * Other timed flags work differently, and will be implemented in their own classes
        """
        if not defender.battle_flags[self.flag]["active"]:
            defender.battle_flags[self.flag]["active"] = True
            defender.battle_flags[self.flag]["counter"] = self.counter
        else:
            print("But it failed!")

class ForceSwitchStatusMove(NonDamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, move_type, category, pp,
            priority=-6, target="opponent", accuracy=100,
            bases=None, effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        trainer = battle.get_opposing_trainer(attacker)
        dragged_pokemon = choice([p for i, p in enumerate(trainer.team) if i != trainer.active_index and not p.is_fainted()])

        if not dragged_pokemon:
            print("But it failed!")
            return

        if not defender.battle_flags.ingrained:
            print(f"{dragged_pokemon.name} was dragged out!")
            trainer.switch_pokemon(dragged_pokemon)
            battle.hazard_manager.on_switch_in(dragged_pokemon, trainer)

class TypeChangingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None,
            new_type=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.new_type = new_type

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        defender.types = [self.new_type]

class TypeAddingMove(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None,
            new_type=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

        self.new_type = new_type

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        defender.types.append(self.new_type)