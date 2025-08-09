from __future__ import annotations
from typing import TYPE_CHECKING
from random import random
from moves.base import DamagingMove, NonDamagingMove

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move
    from battle import Battle

class Thief(DamagingMove):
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
        
        if not attacker.held_item and defender.held_item and defender.ability != "Sticky Hold":
            defender.held_item, attacker.held_item = attacker.held_item, defender.held_item

            print(f"{attacker.name} stole {defender.name}'s {defender.held_item}!")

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
            (a for a in battle.turn_manager.action_manager.actions if a.actor == defender),
            None)
        
        target_move = target_action.move

        if not isinstance(target_move, DamagingMove):
            print("But it failed!")
            return
        
        if defender.battle_flags.recharging:
            target_move = defender.battle_flags.last_used_move

        boosted_power = int(target_move.base_power * 1.5)
        target_move.execute(attacker, defender, battle, calculated_power=boosted_power)