from math import ceil
from random import random, choice
from moves.base import NonDamagingMove
from core.damage import does_move_hit
from core.effects import apply_status, boost_or_drop_stat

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
            self, name="", move_type="", category="", pp=0,
            priority=0, target="opponent", accuracy=100,
            bases=None, effect_overrides=None,
            status_condition=None):
        super().__init__(
            name,move_type, category, pp,
            priority, target, accuracy,
            bases, effect_overrides)

        self.status_condition = status_condition

    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if not defender.status.status:
            success = self.status_condition["function"](attacker, defender, status=self.status_condition["status"])

            if not success:
                print("But it failed!")
        else:
            print(f"{defender.name} already has a status condition!")
            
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
        from utils.enums_data import SinglesMoveTargets
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        target = attacker if self.target == SinglesMoveTargets.USER else defender
        boost_or_drop_stat(target, self.stats)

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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if not defender.battle_flags.cannot_switch:
            defender.battle_flags.cannot_switch = True
            print(f"{defender.name} can no longer escape!")
        else:
            print(f"{defender.name} is already trapped!")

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

        battle.terrain_manager.set_terrain(self.terrain, attacker)
        battle.field_flags.environment = self.terrain.environment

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
        success = super().execute(attacker, defender, battle, **kwargs)
        """
            * These moves are applied similarly, setting the active and counter of the corresponding flag
            * If the flag is already active, the move fails
            * Other timed flags work differently, and will be implemented in their own classes
        """

        if not success:
            return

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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender.types.append(self.new_type)

class IdentifyingMove(NonDamagingMove):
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
        
        if not defender.battle_flags.has_effect("identified"):
            defender.battle_flags.add_effect("identified")
            print(f"{attacker.name} identified its target!")
        else:
            print("But it failed!")