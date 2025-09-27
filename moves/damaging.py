from __future__ import annotations
from typing import TYPE_CHECKING
from random import randint, choice
from moves.base import DamagingMove
from core.damage import get_type_multiplier, does_move_hit
from core.effects import apply_status
from core.status import Burn
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class BindingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            min_turns=0, max_turns=0):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.min_turns = min_turns
        self.max_turns = max_turns
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        held_item = attacker.held_item
        defender.battle_flags["bound"]["active"] = True
        defender.battle_flags["bound"]["counter"] = 7 if held_item == "Grip Claw" else randint(self.min_turns, self.max_turns) # * Grip Claw placeholder
        defender.battle_flags.bound_source = self

        print(f"{defender.name} was trapped!")

# * Thrash, Outrage, Petal Dance
class MultiTurnMove(DamagingMove):
    can_be_called_by_sleep_talk = False

    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if not attacker.battle_flags.locked_move:
            attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.locked_counter = randint(2, 3)
            print(f"{attacker.name} is locked into {self.name}!")
        else:
            print(f"{attacker.name} continues to use {self.name}!")

        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            attacker.battle_flags.locked_move = None
            attacker.battle_flags.locked_counter = 0
            return

        attacker.battle_flags.locked_counter -= 1
        if attacker.battle_flags.locked_counter == 0:
            attacker.battle_flags.locked_move = None
            attacker.status.apply_confusion()

# * Solar Beam, Solar Blade
class ChargingMove(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_copied_by_mimic = False
    can_be_sketch_copied = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

    # TODO: When you return to this, account for sun and Power Herb
    def execute(self, attacker, defender, battle, **kwargs):
        from utils.rules import WEATHER_EFFECTS # ! Temporary, return to top until weather effects are moved to a json

        current_weather = getattr(battle.weather_manager.weather, "name", "Clear")
        weather_rules = WEATHER_EFFECTS.get(current_weather, {})

        if not attacker.is_charging and self.name not in weather_rules.get("instantly_charged_moves", []):
            attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.cannot_switch = True
            print(f"{attacker.name} is charging up!")
        else:
            super().execute(attacker, defender, battle, **kwargs)
            attacker.battle_flags.is_charging = False
            attacker.battle_flags.locked_move = None
            attacker.battle_flags.cannot_switch = False

# * Hyper Beam, Giga Impact, Frenzy Plant, etc.
class RechargeMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        attacker.battle_flags.needs_recharge = success

# * Dig, Fly, Phantom Force
class TwoTurnMove(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_copied_by_mimic = False
    can_be_sketch_copied = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            message=""):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.message = message
        
    def execute(self, attacker, defender, battle, **kwargs):
        if not attacker.battle_flags.is_charging:
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.semi_invulnerable = self.name
            attacker.battle_flags.locked_move = self
            attacker.battle_flags.cannot_switch = True
            print(self.message)
        else:
            if attacker.battle_flags.semi_invulnerable:
                attacker.battle_flags.semi_invulnerable = None
                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None
                attacker.battle_flags.cannot_switch = False

                super().execute(attacker, defender, battle, **kwargs)

class DrainingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            drain_fraction=0.5):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.drain_fraction = drain_fraction

    def apply_damage(self, attacker, defender, battle, **kwargs):
        damage = super().apply_damage(attacker, defender, battle, **kwargs)

        if damage > 0 and not attacker.battle_flags.timed_flags["heal_block"]["active"]:
            heal_amount = int(damage * self.drain_fraction)

            attacker.stats.current_hp = min(attacker.stats.max_hp, attacker.stats.current_hp + heal_amount)

            print(f"{attacker.name} restored {heal_amount} HP!")
            return damage

class RecoilMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            secondary_effects=None, recoil_fraction=0.5):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.secondary_effects = secondary_effects or []
        self.recoil_fraction = recoil_fraction
        
    def apply_damage(self, attacker, defender, battle, **kwargs):
        damage = super().apply_damage(attacker, defender, battle, **kwargs)
        recoil_amount = int(damage * self.recoil_fraction)
        
        attacker.take_damage(recoil_amount)

        print(f"{attacker.name} took {recoil_amount} recoil damage!")
        return damage
    
class RecoilIfMissMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            attacker.take_damage(attacker.stats.max_hp // 2)

# * Dragon Rage and Sonic Boom
class FlatDamageMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            fixed_damage=0):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.fixed_damage = fixed_damage

    def execute(self, attacker, defender, battle, **kwargs):
        multiplier = get_type_multiplier(self, defender.types)

        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self
        battle.turn_manager.last_used_move[attacker] = self

        if attacker.battle_flags.has_effect("cooldown"):
            attacker.battle_flags.remove_effect("cooldown")

        if multiplier == 0:
            print(f"It doesn't affect {defender.name}...")
        else:
            if does_move_hit(attacker, defender, self, **kwargs):
                defender.take_damage(self.fixed_damage)
            else:
                print("But it missed!")

# * Seismic Toss, Night Shade
class LevelBasedDamageMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        multiplier = get_type_multiplier(attacker, defender, self, battle)

        if attacker.battle_flags.has_effect("cooldown"):
            attacker.battle_flags.remove_effect("cooldown")

        if does_move_hit(attacker, defender, self, battle):
            if multiplier == 0:
                print(f"It doesn't affect {defender.name}...")
                return False
            else:
                defender.take_damage(attacker.stats.level)
        else:
            print("But it missed!")
            return False

        if defender.battle_flags.focused:
            defender.battle_flags.focused = False

        if defender.battle_flags.heating_up and self.makes_contact:
            apply_status(attacker, defender, Burn())

        if defender.battle_flags.shell_trap and self.category == "Physical":
            defender.battle_flags.shell_trap_triggered = True
            battle.turn_manager.action_manager.move_to_front(defender)

        return True

# * Future Sight and Doom Desire
class DelayedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            delay=0):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.delay = delay
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        target_trainer = battle.get_opposing_trainer(attacker)
        battle.turn_manager.add_delayed_attack(target_trainer, attacker, self)

    def resolve(self, attacker, defender, battle, **kwargs):
        print(f"{defender.name} took the {self.name}!")
        super().execute(attacker, defender, battle, **kwargs)

# * Dragon Tail and Circle Throw
class ForceSwitchDamagingMove(DamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        trainer = battle.get_opposing_trainer(attacker)

        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if defender.is_fainted():
            return

        dragged_pokemon = choice([p for i, p in enumerate(trainer.team) if i != trainer.active_index and not p.is_fainted()])
        print(dragged_pokemon)

        if not dragged_pokemon:
            return

        if not defender.battle_flags.ingrained:
            print(f"{dragged_pokemon.name} was dragged out!")
            trainer.switch_pokemon(dragged_pokemon)
            battle.hazard_manager.on_switch_in(dragged_pokemon, trainer)

class PivotMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.cannot_switch = False
        
        trainer = battle.get_trainer_of(attacker)
        print(f"{attacker.name} went back to {trainer.name}!")
        incoming_pokemon = trainer.choose_switch()
        trainer.switch_pokemon(incoming_pokemon)
        battle.hazard_manager.on_switch_in(incoming_pokemon, trainer)


class GroundingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender.battle_flags.force_ground()

class TypeLosingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            lose_type=None):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.lose_type = lose_type
        
    def execute(self, attacker, defender, battle, **kwargs):
        if self.lose_type in attacker.types:
            success = super().execute(attacker, defender, battle, **kwargs)

            if not success:
                return
            
            attacker.types.remove(self.lose_type)
        else:
            print("But it failed!")

class ExplodingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        attacker.stats.current_hp = 0

class FalseMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def apply_damage(self, attacker, defender, battle, **kwargs):
        defender_current_hp = defender.stats.current_hp
        damage =  super().apply_damage(attacker, defender, battle, **kwargs)

        if damage >= defender_current_hp:
            defender.stats.current_hp = 1

        return damage
    
class TerrainSettingDamagingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            terrain=None):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.terrain = terrain

    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        battle.terrain_manager.set_terrain(self.terrain)
        battle.field_flags.environment = self.terrain.environment

class CategoryChangingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_category(self, attacker, defender, battle):
        if attacker.stats.get_modified_stat(attacker.stas.attack, "atk") > defender.stats.get_modified_stat(defender.stats.special_attack, "spatk"):
            return "Physical"
        else:
            return "Special"
        
@register_move("gigaton-hammer")
@register_move("blood-moon")
class GigatonHammer(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.add_effect("cooldown", {"move": self.name})