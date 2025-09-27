from __future__ import annotations
from typing import TYPE_CHECKING
from random import choice
from moves.base import NonDamagingMove
from core.status import Sleep
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move

@register_move("sleep-talk")
class SleepTalk(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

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
        if isinstance(attacker.status.status, Sleep):
            # TODO: Add a check for moves that can't be called via Sleep Talk
            moves = [move for move in attacker.moves
                     if move.can_be_called_by_sleep_talk]

            if len(moves) == 0:
                print("But it failed!")
                return

            chosen_move = choice(moves)
            chosen_move.execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("copycat")
class Copycat(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        last_move: Move = battle.turn_manager.last_move
        super().execute(attacker, defender, battle, **kwargs)

        if last_move and last_move.can_be_copycat_called:
            print(f"{attacker.name} used {last_move.name}!")
            last_move.execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("mirror-move")
class MirrorMove(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        last_move: Move = defender.battle_flags.last_used_move
        super().execute(attacker, defender, battle, **kwargs)

        if last_move and last_move.can_be_mirrored:
            print(f"{attacker.name} used {last_move.name}!")
            last_move.execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("assist")
class Assist(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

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
        trainer = battle.get_trainer_of(attacker)
        move_pool = [
            move
            for pokemon in trainer.team
            if pokemon != trainer.active_pokemon
            for move in pokemon.moves
            if move.can_be_assist_called
        ]

        if not move_pool:
            print(f"But it failed!")  # Matches in-game failure behavior
            return

        chosen_move = choice(move_pool)
        print(f"{attacker.name} used {chosen_move.name}!")
        chosen_move.execute(attacker, defender, battle, **kwargs)

@register_move("mimic") 
class Mimic(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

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
        defender_last_move: Move = defender.battle_flags.last_used_move
        if not defender_last_move:
            print("But it failed!")
            return
        
        defender_last_move.mimicked = True
        attacker.moves[attacker.moves.index(self)] = defender_last_move

@register_move("sketch")
class Sketch(NonDamagingMove):
    can_be_copycat_called = False
    can_be_called_by_sleep_talk = False
    can_be_assist_called = False
    can_be_mirrored = False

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
        defender_last_move: Move = defender.last_used_move
        if defender_last_move is None:
            print("But it failed!")
            return
        
        attacker.moves[attacker.moves.index(self)] = defender_last_move

@register_move("nature-power")
class NaturePower(NonDamagingMove):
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
        from utils.rules import NATURE_POWER_MOVES
        from factories.move_factory import MoveFactory
        
        current_environment = battle.get_current_environment()

        for environment, move_name in NATURE_POWER_MOVES.items():
            if current_environment in environment:
                move = MoveFactory.create(move_name)
                print(f"{attacker.name} used {move.name}!")
                move.execute(attacker, defender, battle, **kwargs)
                return