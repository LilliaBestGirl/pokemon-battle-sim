from random import choice
from trainer.trainer import Trainer

class AITrainer(Trainer):
    def __init__(self, name, team = None):
        super().__init__(name, team)

    def choose_first_pokemon(self):
        chosen_index = choice([i for i, p in enumerate(self.team)])

        self._set_active_pokemon(chosen_index)

    def choose_action(self, battle):
        from core.battle_components.action_manager import Action, ActionType

        chosen_action = choice(["attack", "switch"])
        available = self._get_available_indices()

        if not available:
            chosen_action = "attack"

        opposing_trainer = battle.get_opposing_trainer(self.active_pokemon)

        if chosen_action == "attack":
            chosen_move = self.choose_move()
            return Action(
                priority=chosen_move.get_priority(self.active_pokemon, opposing_trainer.active_pokemon, battle),
                speed=self.active_pokemon.stats.speed,
                pokemon=self.active_pokemon,
                trainer=self,
                move=chosen_move,
                target_trainer=opposing_trainer,
                action_type=ActionType.MOVE
            )
        elif chosen_action == "switch":
            chosen_pokemon = self.choose_switch()
            if chosen_pokemon:
                return Action(
                    priority=0,
                    speed=self.active_pokemon.stats.speed,
                    pokemon=self.active_pokemon,
                    new_pokemon=chosen_pokemon,
                    trainer=self,
                    action_type=ActionType.SWITCH
                )
    
    def choose_move(self):
        return self.active_pokemon.choose_move()
    
    def choose_switch(self):
        available = self._get_available_indices()

        if available:
            return self.team[choice(available)]
        
        return None
    
    def choose_fainted_pokemon(self, active_pokemon):
        fainted_party = [pokemon for pokemon in self.team if pokemon.is_fainted() and active_pokemon != self.active_pokemon]

        return choice(fainted_party)

    def switch_pokemon(self, pokemon):
        self._set_active_pokemon(self.team.index(pokemon))