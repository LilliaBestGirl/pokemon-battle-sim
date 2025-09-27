from __future__ import annotations
from typing import TYPE_CHECKING
from random import random
from mechanics.delayed_attack import DelayedAttack
from core.battle_components.action_manager import ActionManager, Action

if TYPE_CHECKING:
    from moves.base import Move
    from moves.damaging import DelayedMove
    from core.pokemon import Pokemon
    from trainer.trainer import Trainer
    from battle import Battle

class TurnManager:
    def __init__(self, battle, trainer1, trainer2):
        self.battle: Battle = battle
        self.trainer1: Trainer = trainer1
        self.trainer2: Trainer = trainer2
        self.action_manager = ActionManager()

        self.rooms = {
            "trick_room": {"active": False, "counter": 0},
            "magic_room": {"active": False, "counter": 0},
            "wonder_room": {"active": False, "counter": 0},
        }

        self.delayed_attacks = {
            self.trainer1: None,
            self.trainer2: None
        }

        self.heals  ={
            self.trainer1: [],
            self.trainer2: []
        }

        self.last_move = None

    def perform_turn(self):
        from utils.enums_data import ActionType

        self.determine_actions(self.trainer1, self.trainer2)
        self.action_manager.sort_actions(self.rooms["trick_room"]["active"])

        forced_last_action = self.action_manager.forced_last_action

        battle = self.battle

        while self.action_manager.actions:
            action = self.action_manager.forced_next_action or self.action_manager.get_next_action()

            if action.action_type == ActionType.SWITCH:
                outgoing_pokemon = action.pokemon

                print(f"{outgoing_pokemon.name} is being switched out...")
                outgoing_pokemon.battle_flags.on_switch_out()
                outgoing_pokemon.status.on_switch_out()
                
                incoming_pokemon = action.new_pokemon

                action.trainer.switch_pokemon(incoming_pokemon)
                print(f"Switched into {incoming_pokemon.name}!")
                battle.hazard_manager.on_switch_in(incoming_pokemon, action.trainer)
            elif action.action_type == ActionType.MOVE:
                attacker = action.pokemon
                defender = action.target_trainer.active_pokemon
                move = action.move

                if attacker.battle_flags.has_effect("infatuated"):
                    if attacker.battle_flags.effects["infatuated"]["source"] != defender:
                        attacker.battle_flags.remove_effect("infatuated")
                        print(f"{attacker.name} is no longer infatuated!")

                if not attacker.can_move():
                    move.reset(attacker)
                    continue

                if attacker.is_fainted():
                    continue

                if defender.is_fainted():
                    print("But there was no target...")
                    continue

                if move.sealed:
                    print(f"{attacker.name} couldn't use {move.name} after being sealed!")
                    continue

                if move.category == "Status" and attacker.battle_flags.timed_flags["taunted"]["active"]:
                    print(f"{attacker.name} couldn't use {move.name} after the taunt!")
                    continue

                if attacker.battle_flags.timed_flags["encored"]["active"] and attacker.battle_flags.locked_move:
                    move = attacker.force_move(attacker.battle_flags.locked_move)

                for disabled_move in attacker.battle_flags.disabled_moves:
                    print(f"{disabled_move['move']} == {move.name}")
                    if disabled_move["move"] == move.name:
                        print(f"{attacker.name} couldn't use {move.name}!")
                        return
                    
                if attacker.battle_flags.effects.get("fury_cutter", None) and move.name != "Fury Cutter":
                    attacker.battle_flags.remove_effect("fury_cutter")
                
                print(f"{attacker.name} used {move.name}!")
                move.execute(attacker, defender, battle)

            self.action_manager.sort_actions(self.rooms["trick_room"]["active"])

        if forced_last_action:
            forced_last_action.move.execute(forced_last_action.pokemon, forced_last_action.target, self.battle)
            self.action_manager.forced_last_action = None

        self.end_of_turn_ticks()
        
        for trainer in [self.trainer1, self.trainer2]:
            if trainer.active_pokemon.is_fainted():
                trainer.faint_count += 1
                print(f"{trainer.active_pokemon.name} fainted!")
                incoming_pokemon = trainer.choose_switch()

                if not incoming_pokemon:
                    trainer.active_pokemon = None
                    trainer.active_index = None
                    print(f"{trainer.name} is out of usable Pokemon!")
                    continue

                trainer.switch_pokemon(incoming_pokemon)
                print(f"{incoming_pokemon.name} was sent out!")
                battle.hazard_manager.on_switch_in(incoming_pokemon, trainer)
            
            self.apply_heals(trainer)

    def determine_actions(self, trainer1: Trainer, trainer2: Trainer):
        for trainer in [trainer1, trainer2]:
            action = trainer.choose_action(self.battle)

            self.action_manager.add_action(action)

    def end_of_turn_ticks(self):
        # * Tick down rooms
        for room, room_state in self.rooms.items():
            if room_state["active"] and room_state["counter"] > 0:
                room_state["counter"] -= 1
                if room_state["counter"] <= 0:
                    room_state["active"] = False
                    print(f"{room.replace('_', ' ').title()} is no longer active!")

        # * Tick down delayed attacks
        for trainer, attack in self.delayed_attacks.items():
            if attack:
                attack.delay -= 1
                print(attack.delay)
                if attack.delay == 0:
                    defender = trainer.active_pokemon
                    attack.move.resolve(attack.attacker, defender, battle=self.battle)
                    self.delayed_attacks[trainer] = None
        
        # TODO: Add other end of turn ticks like status effects
        for trainer in [self.trainer1, self.trainer2]:
            active_pokemon = trainer.active_pokemon
            opposing_pokemon = self.battle.get_opposing_trainer(trainer.active_pokemon).active_pokemon

            active_pokemon.battle_flags.on_turn_end()

            if not active_pokemon.battle_flags.imprison or active_pokemon.is_fainted():
                for move in opposing_pokemon.moves:
                    move.is_sealed = False

            if active_pokemon.status.status:
                active_pokemon.status.status.on_turn_end(active_pokemon)

        self.battle.weather_manager.on_turn_end()
        self.battle.terrain_manager.on_turn_end()
        self.battle.screen_manager.on_turn_end()
        self.battle.field_flags.on_turn_end()
    
    def set_room(self, room):
        self.rooms[room]["active"] = True
        self.rooms[room]["counter"] = 5
        print(f"{room.replace('_', ' ').title()} is active!")

    def add_delayed_attack(self, target_trainer: Trainer, attacker: Pokemon, move: DelayedMove):
        if self.delayed_attacks[target_trainer] is None:
            print(f"{attacker.name} foresaw an attack!")
            self.delayed_attacks[target_trainer] = DelayedAttack(attacker, move, move.delay)
        else:
            print("But it failed!")

    def execute_delayed_attack(self, attacker: Pokemon, defender: Pokemon, move: Move):
        move.execute(attacker, defender, self.battle)
    
    def apply_heals(self, trainer):
        for heal in self.heals[trainer]:
            if heal["heal_type"] == "healing_wish":
                self.apply_healing_wish(trainer, heal)
            elif heal["heal_type"] == "lunar_dance":
                self.apply_lunar_dance(trainer, heal)
            elif heal["heal_type"] == "wish":
                self.apply_wish(trainer, heal)

    def apply_healing_wish(self, trainer, heal):
        active = trainer.active_pokemon
        if active and active.not_fainted():
            active.stats.current_hp = active.stats.max_hp
            active.status.status = None

            print(f"{active.name} was fully healed!")
        self.heals[trainer].remove(heal)

    def apply_lunar_dance(self, trainer, heal):
        active = trainer.active_pokemon
        if active and active.not_fainted():
            active.stats.current_hp = active.stats.max_hp
            active.status.status = None

            for move in active.moves:
                move.current_pp = move.max_pp

            print(f"{active.name} was fully healed!")
        self.heals[trainer].remove(heal)

    def apply_wish(self, trainer, heal):
        active = trainer.active_pokemon
        heal["counter"] -= 1
        if active and active.not_fainted() and heal["counter"] == 0:
            active.stats.current_hp = min(active.stats.max_hp, active.stats.current_hp + active.stats.max_hp // 2)

            print(f"{active.name}'s wish came true!")
            self.heals[trainer].remove(heal)

    def simulate_three_turns(self):
        print("===Simulating 3 turns===\n")

        for i in range(1, 4):
            print(f"===Turn {i}===\n")
            self.perform_turn()
            print("\n")

        print("===End of simulation===")