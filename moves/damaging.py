from __future__ import annotations
from typing import TYPE_CHECKING
from random import randint
from moves.base import DamagingMove
from core.damage import get_type_multiplier, does_move_hit
from utils.rules import WEATHER_EFFECTS

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class BindingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, 
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if does_move_hit(attacker, defender, self):
            self.apply_damage(attacker, defender, **kwargs)

            held_item = attacker.held_item
            defender.battle_flags["bound"]["active"] = True
            defender.battle_flags["bound"]["counter"] = 7 if held_item == "Grip Claw" else randint(4, 5) # * Grip Claw placeholder
            defender.battle_flags.bound_source = self
        else:
            print("But it missed!")

# * Thrash, Outrage, Petal Dance
class MultiTurnMove(DamagingMove):
    can_be_called_by_sleep_talk = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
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
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)

    # TODO: When you return to this, account for sun and Power Herb
    def execute(self, attacker, defender, battle, **kwargs):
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
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        attacker.battle_flags.needs_recharge = True

# * Dig, Fly, Phantom Force
class TwoTurnMove(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_copied_by_mimic = False
    can_be_sketch_copied = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if not attacker.is_charging:
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.semi_invulnerable = self.name
            attacker.battle_flags.locked_move = self
            attacker.battle_flags.cannot_switch = True

        else:
            if attacker.semi_invulnerable:
                attacker.battle_flags.semi_invulnerable = None
                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None
                attacker.battle_flags.cannot_switch = False

                super().execute(attacker, defender, battle, **kwargs)

# TODO: Move to unique moves
# class SkyDrop(Move):
#     def __init__(
#             self, name, type, category, pp=0, priority=0, target="opponent",
#             base_power=60, accuracy=100):
#         super().__init__(
#             name, type, category, pp, priority, target,
#             base_power, accuracy)
    
#     def execute(self, attacker, defender, **kwargs):
#         if defender.weight >= 200:
#             print(f"{attacker.name} can't lift {defender.name}!")
#             return

class DrainingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False,
            bases=None, drain_fraction=0.25):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.drain_fraction = drain_fraction

    def apply_damage(self, attacker, defender, battle, **kwargs):
        damage = super().apply_damage(attacker, defender, **kwargs)

        if damage > 0 and not attacker.battle_flags.timed_flags["heal_block"]["active"]:
            heal_amount = int(damage * self.drain_fraction)

            attacker.stats.current_hp = min(attacker.stats.max_hp, attacker.stats.current_hp + heal_amount)

            print(f"{attacker.name} restored {heal_amount} HP!")
            return damage

class RecoilMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False,
            bases=None, recoil_fraction=0.33):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.recoil_fraction = recoil_fraction
        
    def apply_damage(self, attacker, defender, battle, **kwargs):
        damage = super().apply_damage(attacker, defender, battle, **kwargs)
        recoil_amount = int(damage * self.recoil_fraction)
        
        attacker.take_damage(recoil_amount)

        print(f"{attacker.name} took {recoil_amount} recoil damage!")
        return damage
    
class RecoilIfMissMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            attacker.take_damage(attacker.stats.max_hp // 2)

# * Dragon Rage and Sonic Boom
class FlatDamageMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False,
            bases=None, fixed_damage=0):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.fixed_damage = fixed_damage

    def execute(self, attacker, defender, battle, **kwargs):
        multiplier = get_type_multiplier(self, defender.types)

        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self
        battle.turn_manager.last_used_move[attacker] = self

        if multiplier == 0:
            print(f"It doesn't affect {defender.name}...")
        else:
            if does_move_hit(attacker, defender, self, **kwargs):
                defender.take_damage(self.fixed_damage)
            else:
                print("But it missed!")

# * Seismic Toss, Night Shade, and Psywave
class LevelBasedDamageMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False,
            bases=None, damage="exact"):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact)
        
        self.damage = damage # * Exact or varies

    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        multiplier = get_type_multiplier(self, defender.types)

        if does_move_hit(attacker, defender, self, battle):
            if multiplier == 0:
                print(f"It doesn't affect {defender.name}...")
            else:
                if self.damage == "exact":
                    defender.take_damage(attacker.level)
                if self.damage == "varies":
                    damage = randint(
                        attacker.stats.level * 0.5,
                        attacker.stats.level * 1.5)
                    defender.take_damage(damage)
        else:
            print("But it missed!")

# * Future Sight and Doom Desire
class DelayedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False,
            bases=None, delay=0):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.delay = delay
        
    def execute(self, attacker, defender, battle, **kwargs):
        battle = kwargs.get("battle")
        target_trainer = battle.get_opposing_trainer(attacker)
        battle.turn_manager.add_delayed_attack(target_trainer, self)

    def resolve(self, attacker, defender, battle, **kwargs):
        print(f"{defender.name} took the {self.name}!")
        super().execute(attacker, defender, battle, **kwargs)

# * Dragon Tail and Circle Throw
class ForceSwitchDamagingMove(DamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        trainer = battle.get_opposing_trainer(attacker)

        super().execute(attacker, defender, battle, **kwargs)

        if not defender.battle_flags.rooted:
            trainer.switch_pokemon()

class PivotMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.cannot_switch = False
        
        trainer = battle.get_trainer_of(attacker)
        print(f"{attacker.name} went back to {trainer.name}!")
        trainer.switch_pokemon()

class GroundingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        defender.battle_flags.force_ground()

class TypeLosingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None,
            lose_type=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.lose_type = lose_type
        
    def execute(self, attacker, defender, battle, **kwargs):
        if self.lose_type in attacker.types:
            super().execute(attacker, defender, battle, **kwargs)
            attacker.types.remove(self.lose_type)
        else:
            print("But it failed!")