from __future__ import annotations
from typing import TYPE_CHECKING
from core.battle_components.action_manager import Action
from moves.base import NonDamagingMove

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move
    from battle import Battle

class AfterYou(NonDamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_copied_by_mimic = False
    can_be_sketch_copied = False
    can_be_mirrored = False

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

        battle.turn_manager.action_manager.move_to_front(defender)

class Quash(NonDamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_copied_by_mimic = False
    can_be_sketch_copied = False
    can_be_mirrored = False
    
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

        battle.turn_manager.action_manager.move_to_back(defender)