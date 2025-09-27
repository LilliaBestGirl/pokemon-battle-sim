from __future__ import annotations
from typing import TYPE_CHECKING
from random import choice
from utils.enums_data import ActionType

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move

class Action:
    def __init__(
            self, priority, speed, pokemon, trainer,
            move=None, new_pokemon=None, action_type=ActionType.MOVE,
            target_trainer=None, target_slot=0):
        self.priority: int = priority
        self.speed: int = speed
        self.pokemon: Pokemon = pokemon
        self.trainer = trainer
        self.move: Move | None = move
        self.new_pokemon: Pokemon | None = new_pokemon
        self.action_type: ActionType = action_type
        self.target_slot: int = target_slot
        self.target_trainer = target_trainer

    def __lt__(self, other):
        if (
            self.action_type == ActionType.MOVE 
            and self.move.name == "Pursuit"
            and other.action_type == ActionType.SWITCH
            and other.pokemon == self.target_trainer.active_pokemon
        ):
            return True
        
        if (
            other.action_type == ActionType.MOVE
            and other.move.name == "Pursuit"
            and self.action_type == ActionType.SWITCH
            and self.pokemon == other.target_trainer.active_pokemon
        ):
            return False

        if self.action_type == ActionType.SWITCH and other.action_type != ActionType.SWITCH:
            return True
        if other.action_type == ActionType.SWITCH and self.action_type != ActionType.SWITCH:
            return False
        
        if self.action_type == ActionType.SWITCH and other.action_type == ActionType.SWITCH:
            if self.speed != other.speed:
                return self.speed > other.speed
            return choice([True, False])
        
        if self.priority != other.priority:
            return self.priority > other.priority
        
        if self.speed != other.speed:
            return self.speed > other.speed
        
        return choice([True, False])
    
class ActionManager:
    def __init__(self):
        self.actions = []
        self.forced_next_action: Action | None = None
        self.forced_last_action: Action | None = None

    def add_action(self, action: Action):
        self.actions.append(action)

    def get_next_action(self):
        if self.forced_next_action:
            action = self.forced_next_action
            self.forced_next_action = None
            return action

        if self.actions:
            return self.actions.pop(0)

        if self.forced_last_action:
            action = self.forced_last_action
            self.forced_last_action = None
            return action
        
        return None
    
    def sort_actions(self, trick_room):
        for action in self.actions:
            action.speed = action.pokemon.stats.get_modified_stat(action.pokemon.stats.speed, "spd")

        if trick_room:
            self.actions.sort(key=lambda x: (-x.priority, x.speed))
        else:
            self.actions.sort()

    def move_to_front(self, pokemon):
        for i, action in enumerate(self.actions):
            if action.pokemon == pokemon:
                self.forced_next_action = self.actions.pop(i)
                break

    def move_to_back(self, pokemon):
        for i, action in enumerate(self.actions):
            if action.pokemon == pokemon:
                self.forced_last_action = self.actions.pop(i)
                break