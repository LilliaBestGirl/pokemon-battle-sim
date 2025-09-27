from __future__ import annotations
from typing import TYPE_CHECKING
from random import random
from moves.base import DamagingMove, NonDamagingMove
from utils.decorators import register_move
from core.damage import does_move_hit
from core.effects import apply_status
from core.status import Burn

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move
    from battle import Battle

@register_move("thief")
@register_move("covet")
class StealingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=60, effect_overrides=None,
            makes_contact=True, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if random() > 0.996:
            return
        
        # ! Add a condition for when the held item cannot be stolen
        if not attacker.held_item and defender.held_item and defender.ability != "Sticky Hold":
            defender.held_item, attacker.held_item = attacker.held_item, defender.held_item

            print(f"{attacker.name} stole {defender.name}'s {defender.held_item}!")

class BerryEatingMove(NonDamagingMove):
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
        
        # NOTE: Return to this function when items are being implemented (specifically berries)

class ItemSwapMove(NonDamagingMove):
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
        if (attacker.held_item or defender.held_item) and defender.ability != "Sticky Hold":
            defender.held_item, attacker.held_item = attacker.held_item, defender.held_item

            print(f"{attacker.name} stole {defender.name}'s {defender.held_item}!")
        else:
            print("But it failed!")
            return

@register_move("snatch")
class Snatch(NonDamagingMove):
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
        attacker.battle_flags.snatch_prepared = True
        print(f"{attacker.name} is waiting for the opponent's move!")

@register_move("me-first")
class MeFirst(NonDamagingMove):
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

        target_action = next(
            (a for a in battle.turn_manager.action_manager.actions if a.pokemon == defender),
            None)
        
        target_move = target_action.move

        if not isinstance(target_move, DamagingMove):
            print("But it failed!")
            return
        
        if defender.battle_flags.is_charging:
            target_move = defender.battle_flags.last_used_move

        original_getter = target_move.get_base_power

        def boosted_get_base_power(user, target, battle_):
            return int(original_getter(user, target, battle_) * 1.5)

        target_move.get_base_power = boosted_get_base_power

        print(f"{attacker.name} used {target_move.name}!")

        target_move.execute(attacker, defender, battle)

        target_move.get_base_power = original_getter

@register_move("spectral-thief")
class SpectralThief(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if does_move_hit(attacker, defender, self, battle):
            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False

            for stat, amount in defender.stats.stat_changes:
                if amount > 0:
                    attacker.stats.modify_stat(stat, amount)
                    defender.stats.stat_changes[stat] = 0

            print(f"{attacker.name} stole {defender.name}'s positive stat changes!")
            
            damage = self.apply_damage(attacker, defender, battle=battle)
            
            if damage == 0:
                return False
        else:
            attacker.battle_flags.last_hit_move = None
            attacker.move_failed_last_turn = True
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