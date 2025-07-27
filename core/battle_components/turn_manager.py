from __future__ import annotations
from typing import List, Union, Tuple, TYPE_CHECKING
from random import random, shuffle
from collections import defaultdict
from core.battle_components.delayed_attack import DelayedAttack
from core.battle_components.action_manager import ActionManager

if TYPE_CHECKING:
    from moves.base import Move
    from moves.damaging import DelayedMove
    from core.pokemon import Pokemon
    from core.trainer import Trainer

class TurnManager:
    def __init__(self, battle, trainer1, trainer2):
        self.battle = battle
        self.trainer1: Trainer = trainer1
        self.trainer2: Trainer = trainer2
        self.action_manager = ActionManager()

        self.rooms = {
            "Trick Room": {"active": False, "counter": 0},
            "Magic Room": {"active": False, "counter": 0},
            "Wonder Room": {"active": False, "counter": 0},
        }

        self.delayed_attacks = {
            self.trainer1: None,
            self.trainer2: None
        }

        self.last_move = None

    def determine_actions(self):
        pass
        # for trainer in (self.trainer1, self.trainer2):
        #     if len([p for p in trainer.team if p.current_hp > 0]) > 1 and random() < 0.3:
        #         self.actions.append((trainer.active_pokemon.stats.speed, trainer, "switch"))
        #     else:
        #         move = trainer.active_pokemon.locked_move if trainer.active_pokemon.battle_flags.locked_move is not None else trainer.active_pokemon.choose_move()

        #         self.actions.append((trainer.active_pokemon.stats.speed, (trainer.active_pokemon, move), "move"))

    def end_of_turn_ticks(self):
        self.actions = [] # * Clear actions

        # * Tick down rooms
        for room_state in self.rooms.values():
            if room_state["active"] and room_state["counter"] > 0:
                room_state["counter"] -= 1
                if room_state["counter"] <= 0:
                    room_state["active"] = False

        # * Tick down delayed attacks
        for trainer, attack in self.delayed_attacks.items():
            if attack:
                attack.delay -= 1
                if attack.remaining_turns <= 0:
                    defender = trainer.active_pokemon
                    attack.move.resolve(attack.attacker, defender, battle=self.battle)
                    self.delayed_attacks[trainer] = None
        
        # TODO: Add other end of turn ticks like status effects
    
    def set_room(self, room):
        self.rooms[room]["active"] = True
        self.rooms[room]["counter"] = 5

    def add_delayed_attack(self, target_trainer: Trainer, attacker: Pokemon, move: DelayedMove):
        if self.delayed_attacks[target_trainer] is None:
            print(f"{attacker.name} foresaw an attack!")
            self.delayed_attacks[target_trainer] = DelayedAttack(attacker, move, move.delay)
        else:
            print("But it failed!")

    def execute_delayed_attack(self, attacker: Pokemon, defender: Pokemon, move: Move):
        move.execute(attacker, defender, battle=self.battle)