from __future__ import annotations
from typing import TYPE_CHECKING
from random import randint
from math import floor
from core.status import Paralysis, Burn, Poison, BadlyPoisoned

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class StatusComponent:
    def __init__(self, owner: Pokemon):
        self.status = None
        self.owner = owner

    def is_burned(self):
        # TODO: Add a check for Guts to negate stat cut
        return isinstance(self.status, Burn)

    def is_paralyzed(self):
        return isinstance(self.status, Paralysis)
    
    def is_immune(self, status, target=None): 
        if isinstance(status, Burn) and "Fire" in target.types:
            return True
        
        if isinstance(status, Paralysis) and "Electric" in target.types:
            return True
        
        if isinstance(status, (Poison, BadlyPoisoned)) and any(t in ["Poison", "Steel"] for t in target.types):
            return True
        
        return False
    
    def on_switch_out(self):
        # * Unique for BadlyPoisoned: becomes regular Poison when Pokemon switches out
        if self.status == BadlyPoisoned:
            self.status = Poison()
    
    def apply_confusion(self):
        if self.owner.battle_flags.timed_flags["confused"]["active"]:
            # print(f"{self.name} is already confused!") # ! Only for status moves that cause confusion, will be handled by BattleLogger
            return
        
        turns = randint(2, 5)
        self.owner.battle_flags.timed_flags["confused"]["active"] = True
        self.owner.battle_flags.timed_flags["confused"]["counter"] = turns
        print(f"{self.owner.name} became confused!")

    def clear_confusion(self):
        self.owner.battle_flags.timed_flags["confused"]["active"] = False
        self.owner.battle_flags.timed_flags["confused"]["counter"] = 0
        print(f"{self.owner.name} snapped out of confusion!")
    
    def can_act(self):
        self.check_confusion()
        
        if self.status and not self.status.on_turn_start(self):
            return False
        
        if self.battle_flags.flinched:
            print(f"{self.owner.name} flinched and couldn't move!")
            self.battle_flags.flinched = False
            return False
        
        return True
    
    def check_confusion(self):
        if self.owner.battle_flags.timed_flags["confused"]["counter"] <= 0:
            self.clear_confusion()
            return True

        if randint(1,100) <= 33:
            power = 40
            attack = self.owner.stats.get_modified_stat(self.owner.stats.attack, "atk")

            base = (((2 * 50 // 5 + 2) * power * attack // self.owner.stats.defense) // 50) + 2
            modifier = randint(85, 100) / 100

            damage = int(base * modifier)

            print(f"{self.name} hurt itself in confusion!")
            self.take_damage(damage)
            self.owner.battle_flags.timed_flags["confused"]["counter"] -= 1
            return False
        else:
            self.owner.battle_flags.timed_flags["confused"]["counter"] -= 1
            return True

    def handle_leech_seed(self):
        damage = self.owner.stats.max_hp // 8
        opposing_trainer = self.owner.battle.get_opposing_trainer(self.owner)

        self.owner.take_damage(damage)
        print(f"{self.owner.name}'s strength was sapped by Seed!")
        opposing_trainer.active_pokemon.stats.current_hp = min(opposing_trainer.active_pokemon.stats.current_hp + damage, opposing_trainer.active_pokemon.stats.max_hp)

        if self.owner.battle_flags.timed_flags["bide"]["active"]:
            self.owner.battle_flags.damage_stored += damage